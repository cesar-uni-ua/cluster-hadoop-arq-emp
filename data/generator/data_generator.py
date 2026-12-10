#!/usr/bin/env python3
"""Generador de un archivo TXT sintético de telemetría para pruebas con Hadoop.

El tamaño indicado por --size-gb usa GB decimales: 1 GB = 1,000,000,000 bytes.
Se escriben registros completos; por ello el archivo final puede quedar unos
pocos cientos de bytes por debajo del tamaño solicitado segun lo que se 
necesite. 
"""

from __future__ import annotations

import argparse
import random
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

# Periodo histórico simulado de un año.
START_DATE = datetime(2025, 1, 1, 0, 0, 0)
DAYS_IN_PERIOD = 365

# Países y ciudades ficticiamente asignadas a perfiles de usuarios.
LOCATIONS = {
    "Peru": ["Lima", "Arequipa", "Trujillo", "Cusco", "Piura"],
    "Mexico": ["Mexico City", "Guadalajara", "Monterrey", "Puebla"],
    "Colombia": ["Bogota", "Medellin", "Cali", "Barranquilla"],
    "Chile": ["Santiago", "Valparaiso", "Concepcion"],
    "Argentina": ["Buenos Aires", "Cordoba", "Rosario", "Mendoza"],
    "Brazil": ["Sao Paulo", "Rio de Janeiro", "Brasilia", "Curitiba"],
    "Spain": ["Madrid", "Barcelona", "Valencia", "Seville"],
    "United States": ["Miami", "New York", "Los Angeles", "Chicago"],
    "Ecuador": ["Quito", "Guayaquil", "Cuenca"],
    "Costa Rica": ["San Jose", "Alajuela", "Cartago"],
}

COUNTRY_WEIGHTS = [18, 15, 13, 10, 10, 10, 9, 7, 5, 3]
AGE_RANGES = [(18, 24), (25, 34), (35, 44), (45, 54), (55, 70)]
AGE_WEIGHTS = [24, 35, 22, 13, 6]

DEVICES = ["Android", "iOS", "Web"]
DEVICE_WEIGHTS = [48, 32, 20]
NETWORKS = ["wifi", "mobile_4g", "mobile_5g", "ethernet"]
NETWORK_WEIGHTS = [52, 28, 17, 3]
APP_VERSIONS = ["2.1.0", "2.2.0", "2.3.1", "2.4.0", "2.4.1"]
VERSION_WEIGHTS = [8, 12, 20, 30, 30]

# event -> pantalla asociada
EVENT_SCREENS = {
    "app_open": "splash",
    "login": "login",
    "home_view": "home",
    "product_view": "products",
    "search": "search",
    "category_view": "categories",
    "profile_view": "profile",
    "notification_click": "notifications",
    "add_to_cart": "cart",
    "remove_from_cart": "cart",
    "checkout_start": "checkout",
    "purchase": "confirmation",
    "payment_failed": "checkout",
    "logout": "login",
    "app_close": "exit",
}

BROWSE_EVENTS = [
    "product_view",
    "search",
    "category_view",
    "profile_view",
    "notification_click",
]
BROWSE_WEIGHTS = [38, 24, 18, 10, 10]

BUFFER_LIMIT = 4 * 1024 * 1024  # 4 MiB de datos pendientes por escritura.


def build_user_profiles(number_of_users: int, rng: random.Random) -> list[tuple]:
    """Crea perfiles una sola vez para mantener sus atributos entre eventos."""
    profiles = []
    countries = list(LOCATIONS)

    for _ in range(number_of_users):
        country = rng.choices(countries, weights=COUNTRY_WEIGHTS, k=1)[0]
        city = rng.choice(LOCATIONS[country])
        age_min, age_max = rng.choices(AGE_RANGES, weights=AGE_WEIGHTS, k=1)[0]
        age = rng.randint(age_min, age_max)
        gender = rng.choices(
            ["female", "male", "non_binary", "unspecified"],
            weights=[48, 48, 1, 3],
            k=1,
        )[0]
        device = rng.choices(DEVICES, weights=DEVICE_WEIGHTS, k=1)[0]

        if device == "Android":
            operating_system = rng.choice(["Android_13", "Android_14", "Android_15"])
        elif device == "iOS":
            operating_system = rng.choice(["iOS_17", "iOS_18", "iOS_19"])
        else:
            operating_system = rng.choice(["Windows_11", "macOS_15", "Linux"])

        app_version = rng.choices(APP_VERSIONS, weights=VERSION_WEIGHTS, k=1)[0]
        network = rng.choices(NETWORKS, weights=NETWORK_WEIGHTS, k=1)[0]
        profiles.append((age, country, city, gender, device, operating_system, app_version, network))

    return profiles


def make_session_actions(rng: random.Random) -> list[str]:
    """Crea una secuencia plausible de eventos para una sesión."""
    actions = ["app_open"]

    if rng.random() < 0.78:
        actions.append("login")

    actions.append("home_view")
    for _ in range(rng.randint(1, 4)):
        actions.append(rng.choices(BROWSE_EVENTS, weights=BROWSE_WEIGHTS, k=1)[0])

    # Una parte de las sesiones incluye actividad de carrito y pago.
    if rng.random() < 0.30:
        actions.append("add_to_cart")
        if rng.random() < 0.72:
            actions.append("checkout_start")
            if rng.random() < 0.88:
                actions.append("purchase")
            else:
                actions.append("payment_failed")
        elif rng.random() < 0.15:
            actions.append("remove_from_cart")

    if rng.random() < 0.12:
        actions.append("logout")

    actions.append("app_close")
    return actions


def format_record(
    event_number: int,
    session_number: int,
    user_number: int,
    profile: tuple,
    event_name: str,
    timestamp: datetime,
    session_duration: int,
    rng: random.Random,
) -> bytes:
    age, country, city, gender, device, operating_system, app_version, network = profile

    if event_name == "purchase":
        purchase_amount = f"{rng.uniform(8.0, 650.0):.2f}"
        status = "success"
    elif event_name == "payment_failed":
        purchase_amount = "0.00"
        status = "failed"
    else:
        purchase_amount = "0.00"
        status = rng.choices(["success", "error", "timeout"], weights=[97, 2, 1], k=1)[0]

    # Tiempos de respuesta con una cola pequeña de respuestas lentas.
    response_time_ms = (
        rng.randint(1000, 3500) if rng.random() < 0.025 else rng.randint(35, 950)
    )
    screen = EVENT_SCREENS[event_name]

    line = (
        f"event_id=EVT{event_number:012d}"
        f"|user_id=USR{user_number:08d}"
        f"|session_id=SES{session_number:010d}"
        f"|timestamp={timestamp:%Y-%m-%d %H:%M:%S}"
        f"|age={age}"
        f"|country={country}"
        f"|city={city}"
        f"|gender={gender}"
        f"|device={device}"
        f"|operating_system={operating_system}"
        f"|app_version={app_version}"
        f"|event={event_name}"
        f"|screen={screen}"
        f"|session_duration={session_duration}"
        f"|network={network}"
        f"|response_time_ms={response_time_ms}"
        f"|status={status}"
        f"|purchase_amount_usd={purchase_amount}\n"
    )
    return line.encode("utf-8")


def generate_file(
    output_path: Path,
    target_bytes: int,
    number_of_users: int,
    seed: int,
    progress_mb: int,
) -> None:
    rng = random.Random(seed)
    print(f"Creando {number_of_users:,} perfiles de usuario...", flush=True)
    profiles = build_user_profiles(number_of_users, rng)
    print(f"Generando archivo: {output_path.resolve()}", flush=True)
    print(f"Objetivo: {target_bytes:,} bytes ({target_bytes / 1_000_000_000:.2f} GB)", flush=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    buffer = bytearray()
    bytes_written = 0
    event_number = 0
    session_number = 0
    sessions_written = 0
    next_progress = progress_mb * 1_000_000
    start_clock = time.monotonic()
    progress_interval = max(1, progress_mb) * 1_000_000

    try:
        with output_path.open("wb") as output_file:
            while True:
                session_number += 1
                user_index = rng.randrange(number_of_users)
                user_number = user_index + 1
                profile = profiles[user_index]

                seconds_from_start = rng.randrange(DAYS_IN_PERIOD * 24 * 60 * 60)
                session_start = START_DATE + timedelta(seconds=seconds_from_start)
                elapsed_seconds = 0
                session_has_written_event = False

                for event_name in make_session_actions(rng):
                    if event_name != "app_open":
                        elapsed_seconds += rng.randint(3, 180)
                    candidate_event_number = event_number + 1
                    event_time = session_start + timedelta(seconds=elapsed_seconds)
                    record = format_record(
                        event_number=candidate_event_number,
                        session_number=session_number,
                        user_number=user_number,
                        profile=profile,
                        event_name=event_name,
                        timestamp=event_time,
                        session_duration=elapsed_seconds,
                        rng=rng,
                    )

                    # Nunca se corta un registro: el archivo termina en un salto de línea.
                    if bytes_written + len(buffer) + len(record) > target_bytes:
                        if buffer:
                            output_file.write(buffer)
                            bytes_written += len(buffer)
                            buffer.clear()
                        break

                    buffer.extend(record)
                    event_number = candidate_event_number
                    if not session_has_written_event:
                        sessions_written += 1
                        session_has_written_event = True
                    if len(buffer) >= BUFFER_LIMIT:
                        output_file.write(buffer)
                        bytes_written += len(buffer)
                        buffer.clear()

                    current_size = bytes_written + len(buffer)
                    if current_size >= next_progress:
                        elapsed = max(time.monotonic() - start_clock, 0.001)
                        rate_mbps = current_size / elapsed / 1_000_000
                        print(
                            f"Progreso: {current_size / 1_000_000_000:.2f} GB "
                            f"| registros: {event_number:,} "
                            f"| velocidad media: {rate_mbps:.1f} MB/s",
                            flush=True,
                        )
                        next_progress = current_size + progress_interval
                else:
                    continue
                # El bucle interno terminó porque el próximo registro excedía el objetivo.
                break

            if buffer:
                output_file.write(buffer)
                bytes_written += len(buffer)
                buffer.clear()

    except OSError as exc:
        print(f"\nError al escribir el archivo: {exc}", file=sys.stderr)
        print("Comprueba que la unidad tenga espacio libre y permisos de escritura.", file=sys.stderr)
        raise

    elapsed = time.monotonic() - start_clock
    actual_size = output_path.stat().st_size
    print("\nGeneración finalizada.")
    print(f"Archivo: {output_path.resolve()}")
    print(f"Tamaño: {actual_size:,} bytes ({actual_size / 1_000_000_000:.3f} GB)")
    print(f"Registros: {event_number:,}")
    print(f"Sesiones representadas: {sessions_written:,}")
    print(f"Usuarios disponibles: {number_of_users:,}")
    print(f"Tiempo: {elapsed / 60:.1f} minutos")
    print("Formato: UTF-8, un evento por línea, campos separados por '|'.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Genera un TXT de telemetría sintética para prácticas con Hadoop."
    )
    parser.add_argument("--output", default="app_telemetry.txt", help="Ruta del TXT de salida")
    parser.add_argument(
        "--size-gb", type=float, default=4.0,
        help="Tamaño objetivo en GB decimales (por defecto: 4.0)",
    )
    parser.add_argument(
        "--users", type=int, default=100_000,
        help="Cantidad de perfiles de usuario (por defecto: 100000)",
    )
    parser.add_argument("--seed", type=int, default=42, help="Semilla para reproducir los datos")
    parser.add_argument(
        "--progress-mb", type=int, default=250,
        help="Mostrar progreso cada cantidad aproximada de MB (por defecto: 250)",
    )
    args = parser.parse_args()

    if args.size_gb <= 0:
        parser.error("--size-gb debe ser mayor que cero")
    if args.users <= 0:
        parser.error("--users debe ser mayor que cero")
    if args.progress_mb <= 0:
        parser.error("--progress-mb debe ser mayor que cero")
    return args


def main() -> None:
    args = parse_args()
    target_bytes = int(args.size_gb * 1_000_000_000)
    generate_file(
        output_path=Path(args.output),
        target_bytes=target_bytes,
        number_of_users=args.users,
        seed=args.seed,
        progress_mb=args.progress_mb,
    )


if __name__ == "__main__":
    main()

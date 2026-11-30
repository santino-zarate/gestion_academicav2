"""Punto de entrada de la aplicación."""

from academico.almacenamiento import cargar


def main() -> None:
    """Arranca la app: carga datos y, en fases futuras, abre la ventana principal."""
    resultado = cargar()
    if not resultado["ok"]:
        print(f"error al cargar: {resultado['error']}")
        return

    datos = resultado["dato"]
    aviso = resultado.get("aviso")
    if aviso:
        print(f"aviso: {aviso}")

    print("datos cargados ok")
    print(f"alumnos: {len(datos['alumnos'])}")
    print(f"materias: {len(datos['materias'])}")
    print(f"notas: {len(datos['notas'])}")


if __name__ == "__main__":
    main()
import pandas as pd

# Nombre del archivo Excel
EXCEL_FILE = "base_1.xlsx"

# Nombre del archivo Markdown de salida
OUTPUT_MD = "natural_ia.md"


def limpiar_texto(texto):
    if pd.isna(texto):
        return ""
    texto = str(texto).strip()
    texto = " ".join(texto.split())  # elimina espacios dobles
    return texto


def generar_markdown():
    print("📖 Leyendo archivo Excel...")
    df = pd.read_excel(EXCEL_FILE)

    # Verificar columnas
    columnas_esperadas = ["NOMBRE_PRODUCTO", "FUNCIONALIDAD"]
    for col in columnas_esperadas:
        if col not in df.columns:
            raise ValueError(f"❌ No se encontró la columna: {col}")

    # Limpieza básica
    print("🧹 Limpiando datos...")
    df = df[columnas_esperadas]
    df = df.dropna()
    df["NOMBRE_PRODUCTO"] = df["NOMBRE_PRODUCTO"].apply(limpiar_texto)
    df["FUNCIONALIDAD"] = df["FUNCIONALIDAD"].apply(limpiar_texto)

    # Eliminar filas vacías después de limpiar
    df = df[(df["NOMBRE_PRODUCTO"] != "") & (df["FUNCIONALIDAD"] != "")]

    # Eliminar duplicados
    df = df.drop_duplicates()

    print(f"✅ Total productos válidos: {len(df)}")

    print("📝 Generando archivo Markdown...")

    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write("# Catálogo de Productos Naturales\n\n")

        for _, row in df.iterrows():
            producto = row["NOMBRE_PRODUCTO"]
            funcionalidad = row["FUNCIONALIDAD"]

            f.write(f"## Producto: {producto}\n\n")
            f.write("### Funcionalidad\n")
            f.write(f"{funcionalidad}\n\n")
            f.write("---\n\n")

        # Aviso legal al final
        f.write("## Aviso Importante\n\n")
        f.write("La información proporcionada es educativa y no sustituye asesoramiento médico profesional. ")
        f.write("Consulte a un profesional de la salud antes de consumir suplementos.\n")

    print(f"🎉 Archivo '{OUTPUT_MD}' generado correctamente.")


if __name__ == "__main__":
    generar_markdown()

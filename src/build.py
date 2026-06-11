import json
from pathlib import Path
from io import StringIO


def get_palettes(directory: str) -> list[Path]:
    paths: list[Path] = []

    for file in Path(directory).iterdir():
        if file.is_file() and file.suffix.lower() == ".json":
            paths.append(file)

    return paths


def load_palette(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def create_solid_brush(name: str, color: str) -> str:
    return f'\t<SolidColorBrush x:Key="{name}" Color="{color}" />'


def create_gradient_brush(name: str, color: str) -> str:
    return f'''\t<LinearGradientBrush x:Key="{name}" StartPoint="0,0.5" EndPoint="1,0.5">
        <GradientStop Offset="0" Color="Transparent" />
        <GradientStop Offset="0.50" Color="{color}" />
        <GradientStop Offset="1" Color="Transparent" />
    </LinearGradientBrush>'''


def create_theme_file(base: list[str], palette: dict):
    META_KEYS = {"Name", "IsDark", "HasBlur", "GradientBrushes"}
    PLACEHOLDER = "<!-- PALETTE_INSERTION_POINT -->"

    gradient_brushes = set(palette["GradientBrushes"])
    colors_index = None
    content = StringIO()


    content.write("<!--\n")
    content.write("\tName: NebulaFlow:")
    content.write(palette["Name"])
    content.write("\n")
    content.write("\tIsDark: ")
    content.write(str(palette["IsDark"]))
    content.write("\n")
    content.write("\tHasBlur: ")
    content.write(str(palette["HasBlur"]))
    content.write("\n")
    content.write("-->")
    content.write("\n")
    content.write("\n")

    for index, line in enumerate(base):
        if line.strip() == PLACEHOLDER:
            colors_index = index
            content.write("\t<!-- Brushes -->\n")
            break
        else:
            content.write(line)

    if colors_index is None:
        raise ValueError(f"Placeholder '{PLACEHOLDER}' not found in Base.xaml")

    for key, value in palette.items():
        if key in META_KEYS:
            continue

        elif key not in gradient_brushes:
            content.write(create_solid_brush(key, value))

        else:
            content.write("\n")
            content.write(create_gradient_brush(key, value))

        content.write("\n")

    for line in base[colors_index + 1 :]:
        content.write(line)

    file = Path(f"./../themes/NebulaFlow.{palette['Name'].replace(' ', '.')}.xaml")
    file.parent.mkdir(parents=True, exist_ok=True)

    with file.open("w", encoding="utf-8") as xaml:
        xaml.write(content.getvalue())


if __name__ == "__main__":
    with open("./base.xaml", "r", encoding="utf-8") as base_file:
        base_content = base_file.readlines()

    palettes = get_palettes("./palettes")
    for palette in palettes:
        create_theme_file(base_content, load_palette(palette))

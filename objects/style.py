import os

from tkinter import font, PhotoImage

# A default root must be defined and passed before fonts can be defined
class Fonts:
    def __init__(self, root):
        self.brand_font:font.Font = font.Font(
            family = "Aptos Narrow",
            size = 10
        )

        self.buffer_font:font.Font = font.Font(
            family = "OCR A Extended",
            size = 28
        )


class Colors:
    debug:str = "#f542d1"
    bg:str = "#404345"
    solar_panel:str = "#342722"
    solar_outline:str = "#3b3031"
    logo:str = "#e8cd1a"
    lcd:str = "#b6c094"
    button_press:str = "#333436"


class Images:
    def __init__(self, root):
        self.num_buttons:dict[int,PhotoImage] = {}

        for number in range(10):
            self.num_buttons[number] = PhotoImage(
                file=self.asset_path(f"{number}.png")
            )

        self.op_buttons:dict[str,PhotoImage] = {}
        operations:list[str] = [
            "Clear", "Decimal", "Divide", "Equals", "Minus", "MM",
            "Modulo", "MP", "MRC", "Multiply", "Off", "Plus", "Sqrt"
        ]

        for op in operations:
            self.op_buttons[op] = PhotoImage(
                file=self.asset_path(f"{op}.png")
            )


    def asset_path(self, filename:str) -> str:
        base_path:str = os.path.dirname(os.path.abspath(__file__))
        project_path:str = os.path.join(base_path, "..")
        return os.path.join(project_path, "assets", filename)


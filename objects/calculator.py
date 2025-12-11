import os

import tkinter as tk

from objects.style import Fonts, Colors, Images
from objects.calc_processor import CalculatorProcessor


class Calculator:
    def __init__(self):
        # Root window configuration
        self.root:tk.Tk = tk.Tk()
        self.root.geometry("460x680")
        self.root.title("Calculator")
        self.root.configure(bg=Colors.bg)
        # A minimum window size is set to prevent elements from being hidden
        self.root.wm_minsize(440, 680)
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=8)     # Header
        self.root.rowconfigure(1, weight=16)    # LCD
        self.root.rowconfigure(2, weight=1)     # CE, Memory buttons
        self.root.rowconfigure(3, weight=1)     # Operation buttons group
        self.root.rowconfigure(4, weight=1)     # Submit buttons group

        # Fonts, Images, and Colors are stored in style.py for easy and consistent styling
        # Colors is a static class that does not rely on Tkinter
        # So it does not need to be a Calculator attribute
        self.fonts = Fonts(self.root)
        self.images = Images(self.root)

        # Load the Tkinter elements in each group one group at a time
        self.create_header()
        self.create_lcd()
        self.create_control_buttons()
        self.create_operations_buttons()
        self.create_submit_buttons()

        # The processor handles the actual logic and calculations of the calculator
        self.processor = CalculatorProcessor()

        # Handle keyboard events for easy use (who likes using the mouse anyways)
        self.root.bind("<Key>", self.on_key_press)

        self.root.mainloop()


    def create_header(self):
        self.header:tk.Frame = tk.Frame(self.root, bg=Colors.bg)

        # panel_canvas column = 25% ; brand_label column = 75%
        # Canvas' don't play nicely with column size though. Even if you disable propagation
        # Their size definitions override frame sizes
        self.header.columnconfigure(0, weight=1)
        self.header.columnconfigure(1, weight=3)
        self.header.rowconfigure(0, weight=1)

        self.header.grid(row=0, column=0, sticky="nsew")

        # Create canvas for solar panel to be drawn on in column 0
        self.panel_canvas:tk.Canvas = tk.Canvas(
            self.header, bg=Colors.bg, highlightthickness=0, width=150, height=20
        )
        self.panel_canvas.grid(row=0, column=0, sticky="nsew")

        # Draw solar panel in column 0
        for panel in range(4):
            self.panel_canvas.create_rectangle(
                30 * (panel + 1), 20, 30 * (panel + 2), 60,
                fill=Colors.solar_panel, outline=Colors.solar_outline, width=2
            )

        # Draw brand logo in column 1
        self.brand_label:tk.Label = tk.Label(
            self.header, anchor='e', text="ELECTRONIC CALCULATOR",
            bg=Colors.bg, fg=Colors.logo, font=self.fonts.brand_font
        )
        self.brand_label.grid(row=0, column=1, sticky="nsew", padx=20, pady=(15, 1))


    def _update_lcd_position(self, event):
        self.buffer.coords(
            self.buffer_text, event.width - 4, 5
        )


    def create_lcd(self):
        self.lcd:tk.Frame = tk.Frame(self.root, bg=Colors.bg)

        # Use the whole row and column space
        self.lcd.rowconfigure(0, weight=1)
        self.lcd.columnconfigure(0, weight=1)
        self.lcd.grid(row=1, column=0, sticky="nsew", padx=30, pady=(38, 38))

        # Originally, I was going to use a label for this
        # But this font has an ascent and descent that creates invisible padding.
        # The font refused to put text near the lcd border. Using a canvas is a workaround
        self.buffer:tk.Canvas = tk.Canvas(self.lcd, bg=Colors.lcd, highlightthickness=0, width=150, height=15)
        self.buffer.grid(row=0, column=0, sticky="nsew")

        # This represents the buffer for which numbers are stored
        # We can then perform operations on this number
        self.buffer_text = self.buffer.create_text(
            0, 0, anchor="ne", text="0",
            font=self.fonts.buffer_font, fill="black"
        )

        self.operation_text = self.buffer.create_text(
            0, 0, anchor="nw", text="",
            font=self.fonts.buffer_font, fill="black"
        )

        # When the size of the lcd updates, move the buffer text to be right-aligned in the lcd
        self.buffer.bind("<Configure>", self._update_lcd_position)


    # Submit an operation to the processor and propagate it's buffer to self.buffer_text
    def submit_operation(self, operation:str):
        new_buffer:str = self.processor.submit_operation(operation)
        self.buffer.itemconfig(self.buffer_text, text=new_buffer)
        self.buffer.itemconfig(self.operation_text, text=operation)


    # Submit a number to the processor and propagate it's buffer to self.buffer_text
    def submit_number(self, number:int):
        new_buffer:str = self.processor.submit_number(number)
        self.buffer.itemconfig(self.buffer_text, text=new_buffer)


    # Number button constructor (As the number buttons all call the same submit_number function)
    def create_number_button(self, parent_frame:tk.Frame, number:int) -> tk.Button:
        return tk.Button(
            parent_frame, image=self.images.num_buttons[number],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.submit_number(number)
        )


    # Clears values in the processor, updates the buffer_text, and clears the operation_text
    def clear(self):
        self.buffer.itemconfig(self.buffer_text, text=self.processor.clear())
        self.buffer.itemconfig(self.operation_text, text="")


    def create_control_buttons(self):
        self.control_buttons:tk.Frame = tk.Frame(self.root, bg=Colors.bg)

        self.control_buttons.rowconfigure(0, weight=1)

        # Evenly distribute columns for the four control buttons
        for column in range(4):
            self.control_buttons.columnconfigure(column, weight=1)

        self.control_buttons.grid(row=2, column=0, sticky="nsew", pady=(0, 10))

        # Clear button : Resets all but the memory buffer in the processor
        self.clear_button:tk.Button = tk.Button(
            self.control_buttons, image=self.images.op_buttons["Clear"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.clear()
        )
        self.clear_button.grid(row=0, column=0, sticky="w", padx=(30, 0))

        # MRC (Memory Recall Clear) button : Press once to recall memory; Press again to clear memory
        self.mrc_button:tk.Button = tk.Button(
            self.control_buttons, image=self.images.op_buttons["MRC"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.buffer.itemconfig(self.buffer_text, text=self.processor.memory_recall_clear())
        )
        self.mrc_button.grid(row=0, column=1, sticky="w")

        # M- button : Sets the processor's memory buffer to memory - buffer
        self.mm_button:tk.Button = tk.Button(
            self.control_buttons, image=self.images.op_buttons["MM"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.processor.memory_sub()
        )
        self.mm_button.grid(row=0, column=2, sticky="w")
        self.root.bind("<Control-m>", lambda _: self.press_button(self.mm_button))

        # M+ button : Sets the processor's memory buffer to memory + buffer
        self.mp_button:tk.Button = tk.Button(
            self.control_buttons, image=self.images.op_buttons["MP"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.processor.memory_add()
        )
        self.mp_button.grid(row=0, column=3, sticky="w")
        self.root.bind("<Shift-Key-M>", lambda _: self.press_button(self.mp_button))


    def create_operations_buttons(self):
        self.operations_buttons:tk.Frame = tk.Frame(self.root, bg=Colors.bg)

        # 4x3 grid of buttons
        for row in range(3):
            self.operations_buttons.rowconfigure(row, weight=1)

        for column in range(4):
            self.operations_buttons.columnconfigure(column, weight=1)

        self.operations_buttons.grid(row=3, column=0, sticky="nsew")

        # Row 0
        # Off button
        self.off_button:tk.Button = tk.Button(
            self.operations_buttons, image=self.images.op_buttons["Off"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=exit
        )
        self.off_button.grid(row=0, column=0, sticky="w", padx=(30, 0))

        # Square root button
        self.sqrt_button:tk.Button = tk.Button(
            self.operations_buttons, image=self.images.op_buttons["Sqrt"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.buffer.itemconfig(self.buffer_text, text=self.processor.square_root())
        )
        self.sqrt_button.grid(row=0, column=1, sticky="w", padx=(30, 0))

        # Modulo button
        # This is a "convert to percent" button in some calculators, but modulo seemed more useful
        self.mod_button:tk.Button = tk.Button(
            self.operations_buttons, image=self.images.op_buttons["Modulo"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.submit_operation('%')
        )
        self.mod_button.grid(row=0, column=2, sticky="w", padx=(30, 0))

        # Divide button
        self.div_button:tk.Button = tk.Button(
            self.operations_buttons, image=self.images.op_buttons["Divide"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.submit_operation('/')
        )
        self.div_button.grid(row=0, column=3, sticky="w", padx=(30, 20))

        # 7 8 9 buttons
        self.seven_button:tk.Button = self.create_number_button(self.operations_buttons, 7)
        self.seven_button.grid(row=1, column=0, sticky="w", padx=(30, 0))

        self.eight_button:tk.Button = self.create_number_button(self.operations_buttons, 8)
        self.eight_button.grid(row=1, column=1, sticky="w", padx=(30, 0))

        self.nine_button:tk.Button = self.create_number_button(self.operations_buttons, 9)
        self.nine_button.grid(row=1, column=2, sticky="w", padx=(30, 0))

        # Multiply button
        self.mult_button:tk.Button = tk.Button(
            self.operations_buttons, image=self.images.op_buttons["Multiply"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.submit_operation('*')
        )
        self.mult_button.grid(row=1, column=3, sticky="w", padx=(30, 20))

        # Row 2
        # 4 5 6 buttons
        self.four_button:tk.Button = self.create_number_button(self.operations_buttons, 4)
        self.four_button.grid(row=2, column=0, sticky="w", padx=(30, 0))

        self.five_button:tk.Button = self.create_number_button(self.operations_buttons, 5)
        self.five_button.grid(row=2, column=1, sticky="w", padx=(30, 0))

        self.six_button:tk.Button = self.create_number_button(self.operations_buttons, 6)
        self.six_button.grid(row=2, column=2, sticky="w", padx=(30, 0))

        # Subtract button
        self.sub_button:tk.Button = tk.Button(
            self.operations_buttons, image=self.images.op_buttons["Minus"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.submit_operation('-')
        )
        self.sub_button.grid(row=2, column=3, sticky="w", padx=(30, 20))


    def create_submit_buttons(self):
        # We create two frames within a larger frame to accomidate the addition button's irregular shape
        self.submit_buttons:tk.Frame = tk.Frame(self.root, bg=Colors.bg)

        # The child frames are contained in a 2x1 grid
        self.submit_buttons.rowconfigure(0, weight=1)
        self.submit_buttons.columnconfigure(0, weight=3)
        self.submit_buttons.columnconfigure(1, weight=1)

        self.submit_buttons.grid(row=4, column=0, sticky="nsew")

        # First sub-group is a 3x2 grid
        self.equals_group:tk.Frame = tk.Frame(self.submit_buttons, bg=Colors.bg)
        self.equals_group.rowconfigure(0, weight=1)
        self.equals_group.rowconfigure(1, weight=1)
        self.equals_group.columnconfigure(0, weight=1)
        self.equals_group.columnconfigure(1, weight=1)
        self.equals_group.columnconfigure(2, weight=1)
        self.equals_group.grid(row=0, column=0, sticky="nsew")

        # Second sub-group is a simple 1x1 grid for the big plus
        self.plus_group:tk.Frame = tk.Frame(self.submit_buttons, bg=Colors.bg)
        self.plus_group.rowconfigure(0, weight=1)
        self.plus_group.columnconfigure(0, weight=1)
        self.plus_group.grid(row=0, column=1, sticky="nsew")


        # Packing the equals groups
        # Row 0
        # 1 2 3 buttons
        self.one_button:tk.Button = self.create_number_button(self.equals_group, 1)
        self.one_button.grid(row=0, column=0, sticky="w", padx=(30, 0))

        self.two_button:tk.Button = self.create_number_button(self.equals_group, 2)
        self.two_button.grid(row=0, column=1, sticky="w", padx=(30, 0))

        self.three_button:tk.Button = self.create_number_button(self.equals_group, 3)
        self.three_button.grid(row=0, column=2, sticky="w", padx=(30, 0))

        # Row 1
        # 0 button
        self.zero_button:tk.Button = self.create_number_button(self.equals_group, 0)
        self.zero_button.grid(row=1, column=0, sticky="w", padx=(30, 0))

        # Decimal button
        self.decimal_button:tk.Button = tk.Button(
            self.equals_group, image=self.images.op_buttons["Decimal"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.buffer.itemconfig(self.buffer_text, text=self.processor.submit_decimal())
        )
        self.decimal_button.grid(row=1, column=1, sticky="w", padx=(30, 0))

        # Equals button
        self.equals_button:tk.Button = tk.Button(
            self.equals_group, image=self.images.op_buttons["Equals"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.buffer.itemconfig(self.buffer_text, text=self.processor.equals())
        )
        self.equals_button.grid(row=1, column=2, sticky="w", padx=(30, 0))

        # Add button
        self.plus_button:tk.Button = tk.Button(
            self.plus_group, image=self.images.op_buttons["Plus"],
            borderwidth=0, bg=Colors.bg, activebackground=Colors.button_press, highlightbackground=Colors.bg,
            command=lambda: self.submit_operation('+')
        )
        self.plus_button.grid(row=0, column=0, sticky="nsw", padx=(30, 15))

        
    # Helper function for keyboard events
    # Makes the gui button look like it's being pressed while also running the button's command
    def press_button(self, button:tk.Button):
        button.config(relief="sunken")
        button.invoke()
        button.after(100, lambda: button.config(relief="raised"))


    def on_key_press(self, event):
        if event.keysym == "Escape":
            self.press_button(self.clear_button)
            return
        
        if event.keysym == "Return" or event.keysym == "KP_Enter":
            self.press_button(self.equals_button)
            return

        if event.keysym == "BackSpace":
            self.buffer.itemconfig(
                self.buffer_text, text=self.processor.submit_backspace()
            )
            return

        match(event.char):
            case '1': self.press_button(self.one_button)
            case '2': self.press_button(self.two_button)
            case '3': self.press_button(self.three_button)
            case '4': self.press_button(self.four_button)
            case '5': self.press_button(self.five_button)
            case '6': self.press_button(self.six_button)
            case '7': self.press_button(self.seven_button)
            case '8': self.press_button(self.eight_button)
            case '9': self.press_button(self.nine_button)
            case '0': self.press_button(self.zero_button)

            # M+ and M- are bound under the button definitions
            # M+ is bount to Shift-M
            # M- is bound to Ctrl+m
            case 'm': self.press_button(self.mrc_button)

            case 'r': self.press_button(self.sqrt_button)
            case 'R': self.press_button(self.sqrt_button)
            case '%': self.press_button(self.mod_button)
            case '+': self.press_button(self.plus_button)
            case '-': self.press_button(self.sub_button)
            case '*': self.press_button(self.mult_button)
            case '/': self.press_button(self.div_button)
            case '.': self.press_button(self.decimal_button)
            case 'q': exit()
            case 'Q': exit()
            case _: return


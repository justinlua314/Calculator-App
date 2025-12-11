from math import sqrt, isinf

class CalculatorProcessor:
    def __init__(self):
        # Python numbers : could be int or float
        self.buffer = 0     # The number that is being entered into the buffer
        self.operand = 0    # The number prepared to be operated on
        self.memory = 0     # The number stored in memory to be recalled

        # This flag is referenced when MRC is pressed
        # If False: set the current buffer to memory and set this flag to True
        # If True: set the memory to 0
        self.memory_recalled:bool = False

        # This is set to self.buffer when the equals button is pressed
        # Allows for the repeating of the last operation on the new result
        self.last_buffer = 0

        # The operation that is prepared to occur (%, /, *, -, +)
        self.operation:str = ''

        # The LCD buffer can only hold 17 digits with the root's default width
        # The true buffer will remain as accurate as Python allows
        # The string representation of the buffer will be contained in 17 digits or less
        self.lcd_length_limit:int = 17

        # Should the next submitted number overwrite the buffer?
        # If True: Submitted number replaces the buffer
        # If False: Submitted number is concatenated to the tail of the buffer
        self.overwrite_mode:bool = True

        # This is used to convert the int buffer to a float buffer
        # when the user hits the decimal button
        self.preparing_decimal:bool = False


    # This will be called when self.buffer gets caught in an OverflowError
    def overflow(self) -> str:
        self.clear()
        return "Overflow"


    # This function converts self.buffer into a string that will fit in the LCD buffer
    def scrub_buffer(self) -> str:
        try:
            if isinf(self.buffer):
                return self.overflow()
        except OverflowError:
            return self.overflow()

        buffer_string:str = f"{self.buffer:,}"

        if len(buffer_string) <= self.lcd_length_limit:
            return buffer_string

        decimal:bool = '.' in buffer_string

        if decimal:
            # If we're scrubbing scientific notation, make a best effort to fit it into the lcd
            if 'e' in buffer_string:
                scientific_parts:list[str] = buffer_string.split('e')
                mantissa:str = scientific_parts[0]
                exponent:str = scientific_parts[1]

                return f"{mantissa[:9]}e{exponent}"
            else:
                decimal_parts:list[str] = buffer_string.split('.')
                whole_part:str = decimal_parts[0]
                decimal_part:str = decimal_parts[1]

                if len(whole_part) >= self.lcd_length_limit - 1:
                    # If the whole part is too long, convert it to scientific notation
                    return f"{self.buffer:.9e}"
                else:
                    # Return the entire whole and truncate the decimal to fit
                    decimal_space:int = self.lcd_length_limit - len(whole_part) - 1
                    return f"{whole_part}.{decimal_part[:decimal_space]}"
        else:
            # Reaching this case means the buffer is a whole number that is too large
            # Convert the buffer to scientific notation
            return f"{self.buffer:.9e}"


    # Takes an int arg as the number to be submitted to the buffer
    # Returns self.buffer converted to a string to update Calculator.buffer_text
    def submit_number(self, number:int) -> str:
        if (self.buffer == 0 and not self.preparing_decimal) or self.overwrite_mode:
            self.buffer = number
            self.overwrite_mode = False
        else:
            if self.preparing_decimal:
                self.buffer = float(f"{self.buffer}.{number}")
                self.preparing_decimal = False
            else:
                if self.buffer % 1 == 0:
                    self.buffer = int(str(self.buffer) + str(number))
                else:
                    self.buffer = float(str(self.buffer) + str(number))

        self.memory_recalled = False
        return self.scrub_buffer()


    def submit_decimal(self) -> str:
        # If we have a whole number, add a decimal point. Otherwise, ignore the input
        if self.buffer % 1 == 0 and not self.preparing_decimal:
            if self.overwrite_mode:
                self.buffer = 0
                self.overwrite_mode = False

            self.preparing_decimal = True
            return self.scrub_buffer() + '.'

        self.memory_recalled = False
        return self.scrub_buffer()


    def submit_backspace(self) -> str:
        if self.buffer == 0: return "0"

        buffer_string:str = str(self.buffer)

        if len(buffer_string) == 1:
            self.buffer = 0
            return "0"
        
        buffer_string = buffer_string[:-1]

        if self.buffer % 1 == 0:
            self.buffer = int(buffer_string)
        else:
            if buffer_string[-1] == '.':
                self.buffer = int(buffer_string[:-1])
            else:
                self.buffer = float(buffer_string)

        return self.scrub_buffer()


    # Called when the CE button is pressed. Reset everything except the memory buffer
    def clear(self) -> str:
        self.buffer = 0
        self.operand = 0
        self.operation = ''
        self.last_buffer = 0
        self.overwrite_mode = True
        return "0"


    def memory_add(self): self.memory += self.buffer

    def memory_sub(self): self.memory -= self.buffer


    # Press MRC once to recall the memory buffer. Press again to clear it
    def memory_recall_clear(self) -> str:
        if self.memory_recalled:
            self.memory = 0
        else:
            self.buffer = self.memory
            self.memory_recalled = True

        return self.scrub_buffer()


    # Process the operation stored in self.operation
    def perform_calculation(self):
        match(self.operation):
            case '+': self.buffer += self.operand
            case '-': self.buffer = self.operand - self.buffer
            case '*': self.buffer = self.operand * self.buffer
            case '%': self.buffer = self.operand % self.buffer

            # Automatically performs int division if result has no decimal
            case '/':
                self.buffer = self.operand / self.buffer

                if self.buffer % 1 == 0:
                    self.buffer = int(self.buffer)


    # Evaluates {buffer} {operation} {operand}
    # Returns self.buffer converted to a string to update Calculator.buffer_text
    def equals(self) -> str:
        if self.operand != 0:
            self.last_buffer = self.buffer
            self.perform_calculation()
        elif self.last_buffer != 0:
            self.operand = self.buffer
            self.buffer = self.last_buffer
            self.perform_calculation()

        self.operand = 0
        self.overwrite_mode = True
        self.memory_recalled = False
        return self.scrub_buffer()


    # Valid operations: %, /, *, -, +
    # Returns self.buffer converted to a string to update Calculator.buffer_text
    def submit_operation(self, operation:str) -> str:
        if self.operand != 0:
            self.perform_calculation()

        self.operation = operation
        self.operand = self.buffer
        self.overwrite_mode = True
        self.memory_recalled = False
        return self.scrub_buffer()


    # Perform square root on self.buffer when square root button is pressed
    # nth root is not supported
    def square_root(self) -> str:
        result = sqrt(self.buffer)

        if result % 1 == 0:
            result = int(result)

        self.buffer = result
        self.memory_recalled = False
        return self.scrub_buffer()


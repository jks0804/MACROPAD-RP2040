# SPDX-FileCopyrightText: 2024 Custom Macropad Calculator
# SPDX-License-Identifier: MIT

# Global dictionary to hold the calculator's memory state
calc_state = {
    "current": "",
    "previous": "",
    "operator": "+",
    "operators": ["+", "-", "*", "/"],
    "op_index": 0
}

def update_display(macropad, group):
    """Updates the title bar of the OLED with the current equation"""
    # Only show the operator once the user has committed the first number
    # (i.e. previous is populated). Before that, just show the digits being
    # entered so the title doesn't read " + 7" with a stray leading operator.
    if calc_state["previous"]:
        eq = f"{calc_state['previous']} {calc_state['operator']} {calc_state['current']}"
    elif calc_state["current"]:
        eq = calc_state["current"]
    else:
        eq = "Calculator"
    # group[13] is the title label in code.py
    group[13].text = eq[:20]
    macropad.display.refresh()

def press_num(num):
    """Returns a function that appends a number to the current value"""
    def _press(macropad, group):
        # Prevent numbers from getting too long for the screen
        if len(calc_state["current"]) < 8:
            calc_state["current"] += str(num)
            update_display(macropad, group)
    return _press

def cycle_op(macropad, group):
    """Cycles between +, -, *, / when the encoder button is pressed"""
    # Require at least one number entered before allowing operator cycling,
    # so the title doesn't flash " - " / " * " before any input and look like
    # the user is starting a negative number.
    if not (calc_state["previous"] or calc_state["current"]):
        return

    calc_state["op_index"] = (calc_state["op_index"] + 1) % 4
    calc_state["operator"] = calc_state["operators"][calc_state["op_index"]]

    # If a user already typed a number, move it to memory so they can type the next one
    if calc_state["current"] != "":
        calc_state["previous"] = calc_state["current"]
        calc_state["current"] = ""

    update_display(macropad, group)

def clear_calc(macropad, group):
    """Clears the memory and resets the display"""
    calc_state["current"] = ""
    calc_state["previous"] = ""
    calc_state["operator"] = "+"
    calc_state["op_index"] = 0
    update_display(macropad, group)

def calculate(macropad, group):
    """Evaluates the math equation and displays the result"""
    try:
        if calc_state["previous"] and calc_state["current"]:
            # Build the math string and evaluate it
            expr = f"{calc_state['previous']}{calc_state['operator']}{calc_state['current']}"
            res = eval(expr)

            # Format the result nicely (remove trailing .0 for whole numbers)
            res_str = str(round(res, 4))
            if res_str.endswith(".0"):
                res_str = res_str[:-2]

            calc_state["current"] = res_str
            calc_state["previous"] = ""
            update_display(macropad, group)
    except Exception:
        calc_state["current"] = "Err"
        update_display(macropad, group)


app = {
    "name": "Calculator",
    "macros": [
        # COLOR    LABEL    SEQUENCE (Calling our local functions)
        # 1st row ----------
        (0x002020, "7",     [press_num(7)]),
        (0x002020, "8",     [press_num(8)]),
        (0x002020, "9",     [press_num(9)]),
        # 2nd row ----------
        (0x002020, "4",     [press_num(4)]),
        (0x002020, "5",     [press_num(5)]),
        (0x002020, "6",     [press_num(6)]),
        # 3rd row ----------
        (0x002020, "1",     [press_num(1)]),
        (0x002020, "2",     [press_num(2)]),
        (0x002020, "3",     [press_num(3)]),
        # 4th row ----------
        (0x4F0354, "OP",    [cycle_op]),
        (0x002020, "0",     [press_num(0)]),
        (0x002000, "=",     [calculate]),
        
        # Encoder button ---
        (0x000000, "",      [clear_calc])
    ]
}

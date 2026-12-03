import json
import math
from pathlib import Path
import tkinter as tk
from tkinter import messagebox
import urllib.error
import urllib.request


API_LATEST_URL = "https://api.frankfurter.dev/v1/latest"
API_TIMEOUT_SECONDS = 8
RATE_CACHE_PATH = Path.home() / ".idr_krw_exchange_rates.json"


def format_amount_text(value):
    """Format an amount with Indonesian thousands and decimal separators."""
    cleaned = []
    decimal_found = False
    negative = value.startswith("-")

    for character in value.replace(".", "").lstrip("-"):
        if character.isdigit():
            cleaned.append(character)
        elif character == "," and not decimal_found:
            cleaned.append(character)
            decimal_found = True

    if not cleaned:
        return "-" if negative else ""

    number = "".join(cleaned)
    integer, decimal_separator, fraction = number.partition(",")
    groups = []
    while integer:
        groups.append(integer[-3:])
        integer = integer[:-3]
    formatted = ".".join(reversed(groups))
    if decimal_separator:
        formatted += f",{fraction}"
    if negative:
        formatted = f"-{formatted}"
    return formatted


def parse_localized_amount(value):
    """Convert an amount formatted with Indonesian separators to a float."""
    return float(value.replace(".", "").replace(",", "."))


def format_number(value, decimal_places=2):
    """Format a number using Indonesian separators."""
    formatted = f"{value:,.{decimal_places}f}"
    return formatted.translate(str.maketrans({",": ".", ".": ","}))


def count_amount_characters(value):
    """Count digits and editable punctuation in a formatted amount."""
    return sum(character.isdigit() or character in ",-" for character in value)


def cursor_position_for_amount(value, character_count):
    """Map a logical amount-character count to a formatted string index."""
    if character_count == 0:
        return 0

    characters_seen = 0
    for index, character in enumerate(value):
        if character.isdigit() or character in ",-":
            characters_seen += 1
        if characters_seen >= character_count:
            return index + 1
    return len(value)


def format_amount_input(_event=None):
    """Reformat the amount field while keeping the cursor near its position."""
    raw_value = amount_entry.get()
    cursor = amount_entry.index(tk.INSERT)
    character_count = count_amount_characters(raw_value[:cursor])
    formatted_value = format_amount_text(raw_value)

    if formatted_value != raw_value:
        amount_entry.delete(0, tk.END)
        amount_entry.insert(0, formatted_value)
        amount_entry.icursor(
            cursor_position_for_amount(formatted_value, character_count)
        )


def read_rate_cache():
    """Load saved exchange rates, returning an empty mapping if unavailable."""
    try:
        with RATE_CACHE_PATH.open("r", encoding="utf-8") as cache_file:
            cache = json.load(cache_file)
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[Cache Warning] Could not read saved rates: {exc}")
        return {}

    if not isinstance(cache, dict):
        print("[Cache Warning] Saved rates file has an invalid format.")
        return {}
    return cache


def get_cached_rate(base, quote):
    """Return a validated cached rate and its date for a currency pair."""
    entry = read_rate_cache().get(f"{base}-{quote}")
    if not isinstance(entry, dict):
        return None

    try:
        rate = float(entry["rate"])
    except (KeyError, TypeError, ValueError) as exc:
        print(f"[Cache Warning] Saved rate for {base}-{quote} is invalid: {exc}")
        return None

    if not math.isfinite(rate) or rate <= 0:
        print(f"[Cache Warning] Saved rate for {base}-{quote} is invalid.")
        return None

    rate_date = entry.get("date", "unknown date")
    return rate, str(rate_date)


def save_cached_rate(base, quote, rate, rate_date):
    """Save a fetched rate for offline use and report whether it succeeded."""
    cache = read_rate_cache()
    cache[f"{base}-{quote}"] = {"rate": rate, "date": rate_date}
    try:
        with RATE_CACHE_PATH.open("w", encoding="utf-8") as cache_file:
            json.dump(cache, cache_file, indent=2)
    except OSError as exc:
        print(f"[Cache Warning] Could not save rate for offline use: {exc}")
        return False
    return True


def fetch_exchange_rate():
    """Fetch the latest rate for the currently selected currency direction."""
    base = source_currency.get()
    quote = target_currency.get()
    url = f"{API_LATEST_URL}?from={base}&to={quote}"
    try:
        with urllib.request.urlopen(url, timeout=API_TIMEOUT_SECONDS) as response:
            data = json.loads(response.read().decode("utf-8"))
            if not isinstance(data, dict) or not isinstance(data.get("rates"), dict):
                raise ValueError("Unexpected API response format.")
            rate = data["rates"].get(quote)
            if rate is None:
                raise ValueError(f"{quote} rate not found in API response.")
            rate = float(rate)
            if not math.isfinite(rate) or rate <= 0:
                raise ValueError("API returned an invalid exchange rate.")

            rate_date = data.get("date", "unknown date")
            if not isinstance(rate_date, str):
                rate_date = "unknown date"
            rate_entry.delete(0, tk.END)
            rate_entry.insert(0, str(rate))
            cache_saved = save_cached_rate(base, quote, rate, rate_date)
            status = f"Rate updated: 1 {base} = {rate} {quote} ({rate_date})"
            if not cache_saved:
                status += ". Offline copy could not be saved."
            status_var.set(status)
            print(f"[API] Fetched rate: 1 {base} = {rate} {quote}")
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"[API Warning] {exc}")
        cached_rate = get_cached_rate(base, quote)
        current_rate = rate_entry.get().strip()

        if cached_rate is None:
            status_var.set("Live rate unavailable; enter a rate manually.")
            messagebox.showwarning(
                "API Warning",
                f"Could not fetch the {base} to {quote} rate ({exc}), and no saved "
                "rate is available. Please enter the exchange rate manually."
            )
            return

        saved_rate, rate_date = cached_rate
        if current_rate and not messagebox.askyesno(
            "Saved Rate Available",
            f"The live rate could not be fetched. A saved rate from {rate_date} "
            f"is available (1 {base} = {saved_rate} {quote}). It may be outdated "
            "and will replace the rate currently in the field. Use it?"
        ):
            status_var.set("Live rate unavailable; the current rate was kept.")
            return

        rate_entry.delete(0, tk.END)
        rate_entry.insert(0, str(saved_rate))
        status_var.set(
            f"Using saved rate from {rate_date}: 1 {base} = {saved_rate} {quote}. "
            "It may be outdated."
        )
        messagebox.showwarning(
            "Using Saved Rate",
            f"The live rate could not be fetched ({exc}). Loaded the saved rate "
            f"from {rate_date}; it may be outdated. You can edit it manually."
        )


def switch_currencies():
    """Reverse the conversion direction and invert the current rate if valid."""
    current_rate = rate_entry.get().strip()
    source = source_currency.get()
    target = target_currency.get()
    source_currency.set(target)
    target_currency.set(source)

    rate_inverted = False
    rate_entry.delete(0, tk.END)
    if current_rate:
        try:
            numeric_rate = float(current_rate)
            if math.isfinite(numeric_rate) and numeric_rate > 0:
                rate_entry.insert(0, format(1 / numeric_rate, ".10g"))
                rate_inverted = True
        except ValueError:
            rate_inverted = False

    result_var.set("")
    update_currency_labels()
    if current_rate and not rate_inverted:
        status_var.set(
            "Direction switched. The previous rate was invalid and was cleared; "
            "fetch or enter a new rate."
        )
    else:
        status_var.set(
            f"Direction switched: {source_currency.get()} to {target_currency.get()}. "
            "Fetch or enter a rate if needed."
        )


def update_currency_labels():
    base = source_currency.get()
    quote = target_currency.get()
    amount_currency_label.config(text=base)
    amount_label.config(text=f"Amount ({base}):")
    rate_label.config(text=f"Rate (1 {base} = ? {quote}):")
    result_label.config(text=f"Converted ({quote}):")
    root.title(f"{base} to {quote} Exchange Calculator")


def convert_currency():
    """Convert the entered amount using the displayed exchange rate."""
    raw_amount = amount_entry.get().strip()
    raw_rate = rate_entry.get().strip()

    if not raw_amount or not raw_rate:
        messagebox.showinfo(
            "Missing Input",
            "Please enter both an amount and an exchange rate."
        )
        return

    try:
        amount = parse_localized_amount(raw_amount)
        rate = float(raw_rate)
    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Amount and exchange rate must be valid numbers."
        )
        return

    if not math.isfinite(amount) or not math.isfinite(rate) or amount < 0 or rate <= 0:
        messagebox.showerror(
            "Invalid Value",
            "Amount cannot be negative and rate must be greater than 0."
        )
        return

    converted_amount = amount * rate
    base = source_currency.get()
    quote = target_currency.get()
    result_var.set(f"{format_number(converted_amount, 2)} {quote}")
    summary = (
        f"{format_number(amount, 2)} {base} x {rate} = "
        f"{format_number(converted_amount, 2)} {quote}"
    )
    status_var.set(f"Converted: {summary}")
    print(f"[Converted] {summary}")


def clear_all():
    """Clear the amount, rate, result, and status message."""
    amount_entry.delete(0, tk.END)
    rate_entry.delete(0, tk.END)
    result_var.set("")
    status_var.set("Ready.")


def show_help():
    """Explain the controls and number formats to the user."""
    base = source_currency.get()
    quote = target_currency.get()
    messagebox.showinfo(
        "How to Use",
        f"1. Enter the amount in {base}. It is formatted automatically; "
        "use a comma for decimals (for example, 1.000,50).\n\n"
        f"2. Click Fetch Rate (API), or enter the rate manually. "
        f"The rate means 1 {base} equals the entered amount of {quote}.\n\n"
        "3. Click Convert to see the result.\n\n"
        "Use Switch Direction to reverse the currencies, and Clear All "
        "to reset the fields. Fetch a new rate after switching for the "
        "latest rate in that direction. If fetching fails, a saved rate may "
        "be offered; check its date because it may be outdated."
    )


root = tk.Tk()
root.title("IDR to KRW Exchange Calculator")
root.configure(bg="#e6e5e5")
root.geometry("620x380")

source_currency = tk.StringVar(root, value="IDR")
target_currency = tk.StringVar(root, value="KRW")
result_var = tk.StringVar(root, value="")
status_var = tk.StringVar(
    root,
    value="Enter an amount, fetch or enter a rate, then click Convert. Use How to Use for help."
)

tk.Label(
    root,
    text="Currency Exchange Calculator",
    font=("Arial", 16, "bold"),
    bg="#e6e5e5",
    fg="#111111"
).grid(row=0, column=0, columnspan=2, pady=(16, 12), padx=20, sticky="w")

amount_label = tk.Label(
    root, text="Amount (IDR):", font=("Arial", 11, "bold"), bg="#e6e5e5"
)
amount_label.grid(row=1, column=0, padx=20, pady=6, sticky="w")

amount_frame = tk.Frame(root, bg="#e6e5e5")
amount_frame.grid(row=1, column=1, padx=10, pady=6, sticky="w")
amount_entry = tk.Entry(amount_frame, font=("Arial", 11), width=20)
amount_entry.pack(side="left")
amount_currency_label = tk.Label(
    amount_frame, text="IDR", font=("Arial", 10, "bold"), bg="#e6e5e5"
)
amount_currency_label.pack(side="left", padx=(8, 0))
amount_entry.bind("<KeyRelease>", format_amount_input)

rate_label = tk.Label(
    root,
    text="Rate (1 IDR = ? KRW):",
    font=("Arial", 11, "bold"),
    bg="#e6e5e5"
)
rate_label.grid(row=2, column=0, padx=20, pady=6, sticky="w")
rate_entry = tk.Entry(root, font=("Arial", 11), width=24)
rate_entry.grid(row=2, column=1, padx=10, pady=6, sticky="w")

result_label = tk.Label(
    root, text="Converted (KRW):", font=("Arial", 11, "bold"), bg="#e6e5e5"
)
result_label.grid(row=3, column=0, padx=20, pady=6, sticky="w")
tk.Label(
    root,
    textvariable=result_var,
    font=("Arial", 11, "bold"),
    bg="#ffffff",
    fg="#0b5394",
    width=22,
    relief="sunken",
    anchor="w",
    padx=6,
    pady=3
).grid(row=3, column=1, padx=10, pady=6, sticky="w")

button_frame = tk.Frame(root, bg="#e6e5e5")
button_frame.grid(row=4, column=0, columnspan=2, pady=14, padx=20, sticky="w")
tk.Button(
    button_frame,
    text="Convert",
    font=("Arial", 10, "bold"),
    bg="#2b6cb0",
    fg="white",
    padx=12,
    pady=4,
    command=convert_currency
).pack(side="left", padx=(0, 8))
tk.Button(
    button_frame,
    text="Fetch Rate (API)",
    font=("Arial", 10, "bold"),
    bg="#2f855a",
    fg="white",
    padx=12,
    pady=4,
    command=fetch_exchange_rate
).pack(side="left", padx=(0, 8))
tk.Button(
    button_frame,
    text="Switch Direction",
    font=("Arial", 10, "bold"),
    bg="#805ad5",
    fg="white",
    padx=12,
    pady=4,
    command=switch_currencies
).pack(side="left", padx=(0, 8))
tk.Button(
    button_frame,
    text="Clear All",
    font=("Arial", 10, "bold"),
    bg="#718096",
    fg="white",
    padx=12,
    pady=4,
    command=clear_all
).pack(side="left")

tk.Button(
    root,
    text="How to Use",
    font=("Arial", 9, "bold"),
    bg="#4a5568",
    fg="white",
    padx=10,
    pady=3,
    command=show_help
).grid(row=5, column=0, columnspan=2, padx=20, pady=(0, 4), sticky="w")

tk.Label(
    root,
    textvariable=status_var,
    font=("Arial", 9),
    bg="#e6e5e5",
    fg="#333333"
).grid(row=6, column=0, columnspan=2, padx=20, pady=(4, 0), sticky="w")

root.mainloop()

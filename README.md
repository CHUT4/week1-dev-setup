# IDR to KRW Currency Converter

A simple desktop currency converter built with Python and Tkinter. It supports
converting between Indonesian rupiah (IDR) and South Korean won (KRW).

## Requirements

- Python 3
- An internet connection to fetch the latest exchange rate; saved or manually
   entered rates can still be used offline

Tkinter is included with most standard Python installations.

## Run the application

Open a terminal in this repository and run:

```powershell
python exchange.py
```

## How to use

1. Enter the amount in the currency shown beside the amount field. The input is
   formatted automatically using Indonesian separators: `1.000` means one
   thousand, and `1.000,50` means one thousand and one-half.
2. Click **Fetch Rate (API)** to get the latest reference rate, or enter a rate
   manually. The rate means one unit of the source currency equals the entered
   amount of the target currency (for example, `1 IDR = 0.071802 KRW`).
3. Click **Convert** to display the converted amount.
4. Click **Switch Direction** to reverse the currency pair. Fetch the rate
   again to get the latest rate for the new direction.
5. Click **Clear All** to clear the amount, rate, and result.
6. Click **How to Use** in the application for a quick guide and number-format
   explanation.

## Exchange rate and errors

The rate is provided by the Frankfurter API and is a reference rate, not
necessarily the rate offered by a bank or money changer. Fetching a rate
requires an internet connection. Each successfully fetched rate is saved in
the user's home folder in `.idr_krw_exchange_rates.json` for offline use. If a
later request fails, the application automatically loads the saved rate for
that currency direction and shows its date; cached rates may be outdated. If no
saved rate is available, enter a rate manually. The status line reports whether
the live rate, cached rate, or manual input is in use, and if saving a fetched
rate for offline use fails.

Conversion input and validation:

- Both the amount and exchange rate are required. The amount uses Indonesian
   separators (for example, `1.000,50`); a manually entered rate uses a dot for
   its decimal separator.
- The amount may be zero but cannot be negative. The rate must be a finite
   number greater than zero. Invalid formats and out-of-range values show an
   error dialog and a status message; no conversion is performed.
- When switching direction, the current rate is inverted if valid. Fetch a
   fresh rate afterward for the latest reference rate in the new direction.
- If the API is unreachable, times out, returns invalid data, or no cached rate
   exists, enter a rate manually. A missing, unreadable, or invalid cache cannot
   provide an offline rate; the application logs cache read warnings to the
   console.

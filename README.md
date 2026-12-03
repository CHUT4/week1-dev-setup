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
the user's home folder for offline use, and the application reports if saving
that copy fails. If a later request fails, the application offers the saved
rate for that currency direction and shows its date; cached rates may be
outdated. If no saved rate is available, you can enter a rate manually. An
existing rate is kept unless you confirm replacing it with a cached one.

The amount must be zero or greater, and the exchange rate must be a positive
number. Use a comma for decimal places in the amount and a dot for decimal
places in a manually entered rate.

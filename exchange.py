# Simple CLI currency exchange calculator from IDR to KRW
idr_amount = float(input("Enter amount in IDR: "))
rate_to_krw = float(input("Enter exchange rate (1 IDR = ? KRW): "))

krw_amount = idr_amount * rate_to_krw
print(f"{idr_amount:,.2f} IDR = {krw_amount:,.2f} KRW")
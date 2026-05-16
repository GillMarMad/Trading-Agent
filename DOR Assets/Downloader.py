from dukascopy_download import DukascopyDownloader

downloader = DukascopyDownloader()

df = downloader.get_candles("EUR-USD", 2015, 2026)

downloader.to_csv(df, "./data/EURUSD/EURUSDDaily.csv")

dfWeekly = downloader.resample(df, 'W')
dfMonthly = downloader.resample(df, 'ME')

# downloader.to_csv(dfWeekly, "./data/EURUSD/EURUSDWeekly.csv")
# downloader.to_csv(dfMonthly, "./data/EURUSD/EURUSDMonthly.csv")


print(df.head())
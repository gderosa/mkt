import csv
from datetime import datetime

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation


def main():
    figure, axis = plt.subplots()

    def refresh(_):
        timestamps = []
        prices = []

        with open('prices.csv', newline='') as price_file:
            for row in csv.DictReader(price_file):
                timestamps.append(datetime.fromisoformat(row['datetime']))
                prices.append(float(row['last_price']))

        axis.clear()
        axis.plot(timestamps, prices)
        axis.set_xlabel('Time')
        axis.set_ylabel('Last price')
        axis.set_yscale('log')
        axis.set_title('Last price over time')
        figure.autofmt_xdate()
        figure.tight_layout()

    animation = FuncAnimation(figure, refresh, interval=5_000, cache_frame_data=False)
    refresh(None)
    plt.show()


if __name__ == '__main__':
    main()

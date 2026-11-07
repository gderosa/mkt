import csv
from collections.abc import Iterable
from datetime import datetime

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.artist import Artist
from matplotlib.ticker import FuncFormatter, NullFormatter


def main():
    figure, axis = plt.subplots()

    def refresh(_frame: object) -> Iterable[Artist]:
        timestamps = []
        prices = []

        with open('prices.csv', newline='') as price_file:
            for row in csv.DictReader(price_file):
                timestamps.append(datetime.fromisoformat(row['datetime']))
                prices.append(float(row['last_price']))

        axis.clear()
        lines = axis.plot(timestamps, prices)
        axis.set_xlabel('Time')
        axis.set_ylabel('Last price')
        axis.set_title('Last price over time')
        figure.autofmt_xdate()
        figure.tight_layout()
        return lines

    animation = FuncAnimation(figure, refresh, interval=3_000, cache_frame_data=False)
    refresh(None)
    plt.show()


if __name__ == '__main__':
    main()

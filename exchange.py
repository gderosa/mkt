from enum import Enum
from typing import List
from dataclasses import dataclass

TRADING_ITERATIONS = 10_000
TRADERS = 100
BUY_PROB = 0.60
STARTING_PRICE = 100.00
SHARES = 100


class TradeType(Enum):
    BUY     = +1
    SELL    = -1


@dataclass
class LimitOrder:
    trade_type: TradeType
    quantity: int
    price: float


@dataclass
class OrderBook:
    buy: List[LimitOrder] = []
    sell: List[LimitOrder] = []

    def sort(self):
        self.buy .sort(key=lambda order: order.price, reverse=True)
        self.sell.sort(key=lambda order: order.price)

    def add_order(self, order: LimitOrder):
        if order.trade_type == TradeType.BUY:
            self.buy.append(order)
        if order.trade_type == TradeType.SELL:
            self.sell.append(order)
        self.sort()

    def fill(self):
        pass


if __name__ == '__main__':
    for t in range(TRADING_ITERATIONS):
        for n in range(TRADERS):
            pass


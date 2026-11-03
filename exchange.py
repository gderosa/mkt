from enum import Enum
from typing import List
from dataclasses import dataclass
from datetime import datetime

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
    timestamp: datetime


@dataclass
class OrderBook:
    buy: List[LimitOrder] = []
    sell: List[LimitOrder] = []

    def sort(self):
        self.buy .sort(key=lambda order: order.price, reverse=True)
        self.sell.sort(key=lambda order: order.price)

    def clean(self):
        for l in (self.buy, self.sell):
            for k in range(len(l)):
                if l[k].quantity <= 0:
                    l.pop(k)

    def add_order(self, order: LimitOrder):
        order.timestamp = datetime.now()
        if order.trade_type == TradeType.BUY:
            self.buy.append(order)
        if order.trade_type == TradeType.SELL:
            self.sell.append(order)
        self.sort()

    def fill_orders(self):
        if not self.buy or not self.sell:
            return
        self.sort()
        if self.buy[0].price < self.sell[0].price:
            return

        if self.buy[0].timestamp > self.sell[0].timestamp:
            self.last_price = self.sell[0].price
        else:
            self.last_price = self.buy[0].price

        volume = min(self.buy[0].quantity, self.sell[0].quantity)
        self.buy[0].quantity -= volume
        self.sell[0].quantity -= volume
        self.clean()
                    

            

if __name__ == '__main__':
    for t in range(TRADING_ITERATIONS):
        for n in range(TRADERS):
            pass


from enum import Enum
from typing import List
from dataclasses import dataclass
from datetime import datetime, timedelta
from random import gauss, random, randint

INITIAL_PRICE = 100.00
REL_SIGMA = 0.1
PROB_BUY = 0.6
MAX_SHARES_PER_ORDER = 100
EXPIRY = timedelta(seconds=90)
MAX_INTERVAL = 2.0


class TradeType(Enum):
    BUY     = +1
    SELL    = -1


@dataclass
class LimitOrder:
    trade_type: TradeType
    quantity: int
    price: float
    timestamp: datetime = datetime.now()

    @classmethod
    def default(cls, trade_type: TradeType):
        return cls(trade_type, 1, INITIAL_PRICE, datetime.now()) 


@dataclass
class OrderBook:
    buy:    List[LimitOrder] = [LimitOrder.default(TradeType.BUY)]
    sell:   List[LimitOrder] = [LimitOrder.default(TradeType.SELL)]
    last_price: float = INITIAL_PRICE
    last_volume: int = 0

    def sort(self):
        self.buy .sort(key=lambda order: order.price, reverse=True)
        self.sell.sort(key=lambda order: order.price)

    def clean(self):
        for l in (self.buy, self.sell):
            for k in range(len(l)):
                if l[k].quantity <= 0:
                    l.pop(k)

    def bid(self):
        self.sort()
        return self.buy[0]

    def ask(self):
        self.sort()
        return self.sell[0]

    def add_order(self, order: LimitOrder):
        order.timestamp = datetime.now()
        if order.trade_type == TradeType.BUY:
            self.buy.append(order)
        if order.trade_type == TradeType.SELL:
            self.sell.append(order)
        self.sort()

    def add_random_order(self):
        quantity = randint(1, MAX_SHARES_PER_ORDER)

        trade_type = TradeType.BUY
        price = gauss(self.ask().price, REL_SIGMA)
        if random() > PROB_BUY:
            type = TradeType.SELL
            price = gauss(self.bid().price, REL_SIGMA)

        self.add_order(LimitOrder(trade_type, quantity, price))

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
        self.last_volume = volume
            


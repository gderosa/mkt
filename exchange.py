from enum import Enum
from typing import List
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from random import gauss, random, randint
from time import sleep
import csv

INITIAL_PRICE = 100.00
REL_SIGMA = 0.025
PROB_BUY = 0.515
MAX_SHARES_PER_ORDER = 100
MAX_INTERVAL = 0.17
EXPIRY = MAX_INTERVAL * 60


class TradeType(Enum):
    BUY     = +1
    SELL    = -1


@dataclass
class LimitOrder:
    trade_type: TradeType
    quantity: int
    price: float
    timestamp: datetime = field(default_factory=datetime.now)

    @classmethod
    def default(cls, trade_type: TradeType):
        return cls(trade_type, int(MAX_SHARES_PER_ORDER / 2), INITIAL_PRICE, datetime.now())

    @classmethod
    def default_buy(cls) -> List["LimitOrder"]:
        return [cls.default(TradeType.BUY)]

    @classmethod
    def default_sell(cls) -> List["LimitOrder"]:
        return [cls.default(TradeType.SELL)]


@dataclass
class OrderBook:
    buy:            List[LimitOrder]    = field(default_factory=LimitOrder.default_buy)
    sell:           List[LimitOrder]    = field(default_factory=LimitOrder.default_sell)
    last_price:     float               = INITIAL_PRICE
    last_volume:    int                 = 0

    def sort(self):
        self.buy .sort(key=lambda order: order.price, reverse=True)
        self.sell.sort(key=lambda order: order.price)

    @classmethod
    def clean_orders(cls, orders):
        return [ order for order in orders
            if 
                order.quantity > 0
            and
                datetime.now() - order.timestamp < timedelta(seconds=EXPIRY) ]
    
    def clean(self):
        self.buy    = OrderBook.clean_orders(self.buy)
        self.sell   = OrderBook.clean_orders(self.sell)
        
    def bid(self):
        self.sort()
        try:
            return self.buy[0]
        except IndexError:
            return self.default_order(TradeType.BUY)

    def ask(self):
        self.sort()
        try:
            return self.sell[0]
        except IndexError:
            return self.default_order(TradeType.SELL)

    def bid_price(self):
        return self.bid().price
    def ask_price(self):
        return self.ask().price
    def bid_depth(self):
        return len(self.buy)
    def ask_depth(self):
        return len(self.sell)

    def default_order(self, trade_type):
        '''rudimental market maker'''
        order = LimitOrder.default(trade_type)
        order.price = self.last_price
        return order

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
        price = gauss(self.ask().price, REL_SIGMA * self.ask().price)
        if random() > PROB_BUY:
            trade_type = TradeType.SELL
            price = gauss(self.bid().price, REL_SIGMA * self.bid().price)

        self.add_order(LimitOrder(trade_type, quantity, price))

    def fill_orders(self):
        # stop recursion if...
        if not self.buy or not self.sell:
            return
        self.sort()
        if self.buy[0].price < self.sell[0].price:
            return

        # set price
        if self.buy[0].timestamp > self.sell[0].timestamp:
            self.last_price = self.sell[0].price
        else:
            self.last_price = self.buy[0].price

        # transaction
        volume = min(
            self.buy[ 0].quantity, 
            self.sell[0].quantity
        )
        self.buy[0].quantity    -=  volume
        self.sell[0].quantity   -=  volume
        self.clean()
        self.last_volume        =   volume

        # any more fillable orders?
        self.fill_orders()


if __name__ == '__main__':
    ob = OrderBook()
    with open('prices.csv', 'w', newline='') as price_file:
        price_writer = csv.writer(price_file)
        price_writer.writerow(['datetime', 'last_price'])
    try:
        while(True):
            ob.add_random_order()
            ob.fill_orders()
            with open('prices.csv', 'a', newline='') as price_file:
                csv.writer(price_file).writerow([datetime.now().isoformat(), ob.last_price])
            print(f"last = {ob.last_price} \t ask = {ob.ask_price()} ({ob.ask_depth()} orders) \t bid = {ob.bid_price()} ({ob.bid_depth()} orders)")
            sleep(random() * MAX_INTERVAL)
    except KeyboardInterrupt:
        print("\n")
        print("SELL:")
        for order in ob.sell:
            print(order)
        print("BUY:")
        for order in ob.buy:
            print(order)

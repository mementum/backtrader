#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
###############################################################################
#
# Copyright (C) 2015-2023 Daniel Rodriguez
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
###############################################################################
from __future__ import (absolute_import, division, print_function,
                        unicode_literals)

import datetime

import backtrader as bt


class _ListFeed(bt.feeds.DataBase):
    '''Monthly bars from a plain list of prices (open=high=low=close)'''
    params = (('prices', None),)

    def start(self):
        super(_ListFeed, self).start()
        self._idx = 0

    def _load(self):
        if self._idx >= len(self.p.prices):
            return False
        px = self.p.prices[self._idx]
        dt = datetime.datetime(2010 + self._idx // 12, 1 + self._idx % 12, 1)
        self._idx += 1
        self.lines.datetime[0] = bt.date2num(dt)
        for line in (self.lines.open, self.lines.high,
                     self.lines.low, self.lines.close):
            line[0] = px
        self.lines.volume[0] = 0.0
        self.lines.openinterest[0] = 0.0
        return True


class _Hold(bt.Strategy):
    def next(self):
        if len(self) == 1:
            self.buy(size=100)


def _calmar(prices):
    cerebro = bt.Cerebro(stdstats=False)
    cerebro.adddata(_ListFeed(prices=prices, timeframe=bt.TimeFrame.Months))
    cerebro.addstrategy(_Hold)
    cerebro.addanalyzer(bt.analyzers.Calmar, _name='calmar')
    strat = cerebro.run()[0]
    return strat.analyzers.calmar.calmar


def test_run(main=False):
    # Two price paths that differ only in month 3 and are identical for the
    # last 43 months. The rolling (36 period) Calmar ratio must not depend on
    # a drawdown that has already left the window.
    tail = [100] * 10 + [90] + list(range(101, 132))
    deep = [100, 100, 50, 100] + tail
    shallow = [100, 100, 90, 100] + tail

    c_deep, c_shallow = _calmar(deep), _calmar(shallow)
    if main:
        print('deep early loss: ', c_deep)
        print('small early loss:', c_shallow)

    assert abs(c_deep - c_shallow) < 1e-12


if __name__ == '__main__':
    test_run(main=True)

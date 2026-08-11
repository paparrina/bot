#!/usr/bin/env python3
"""
FOMO Bot - Compound Bot Integration v1.0
Integra reinversión automática con sistema composite

Flujo:
1. Bot ejecuta trade
2. Gana dinero
3. 90% se reinvierte automáticamente
4. Posición siguiente es más grande
5. Efecto compuesto ocurre automáticamente
"""

import json
import asyncio
from datetime import datetime
from typing import Dict, Optional, List
from dataclasses import dataclass, asdict


# ==================== COMPOUND BOT ====================

class CompoundBot:
    """Bot completo con reinversión automática integrada"""
    
    def __init__(self, initial_capital: float, 
                 reinvestment_strategy: str = 'moderate',
                 network: str = 'polygon'):
        """
        Inicializa bot con compounding
        
        reinvestment_strategy:
          'conservative': 80% reinversión
          'moderate': 90% reinversión
          'aggressive': 95% reinversión
        """
        
        self.initial_capital = initial_capital
        self.trading_capital = initial_capital
        self.reserve_capital = 0
        self.reinvestment_strategy = reinvestment_strategy
        self.network = network
        
        # Configuración
        self.reinvest_rates = {
            'conservative': {'reinvest': 0.80, 'reserve': 0.20},
            'moderate': {'reinvest': 0.90, 'reserve': 0.10},
            'aggressive': {'reinvest': 0.95, 'reserve': 0.05},
        }
        
        self.trade_log = []
        self.monthly_summary = []
        self.milestone_alerts = []
    
    # ==================== EXECUTE TRADE WITH COMPOUNDING ====================
    
    async def execute_trade_with_compounding(self, 
                                           token_symbol: str,
                                           composite_score: float,
                                           position_size: Optional[float] = None) -> Dict:
        """
        Ejecuta trade con compounding automático
        
        Flujo:
        1. Calcular tamaño de posición (dinámico según capital)
        2. Ejecutar trade
        3. Si gana: aplicar reinversión automática
        4. Aumentar posición siguiente
        """
        
        # STEP 1: Calcular posición size dinámicamente
        if position_size is None:
            position_size = self._calculate_dynamic_position_size(composite_score)
        
        print(f"\n{'='*80}")
        print(f"🤖 COMPOUND BOT - EXECUTING {token_symbol}")
        print(f"{'='*80}\n")
        
        print(f"Trading Capital: ${self.trading_capital:,.2f}")
        print(f"Position Size: ${position_size:,.2f}")
        print(f"Composite Score: {composite_score:.0f}/100\n")
        
        # STEP 2: Simular trade (en producción: trade real)
        trade_result = self._simulate_trade(token_symbol, position_size, composite_score)
        
        # STEP 3: Aplicar reinversión si gana
        if trade_result['status'] == 'win':
            self._apply_reinvestment(trade_result, token_symbol)
        
        # STEP 4: Guardar en log
        self.trade_log.append({
            'timestamp': datetime.now().isoformat(),
            'symbol': token_symbol,
            'position_size': position_size,
            'result': trade_result['gain_amount'],
            'status': trade_result['status'],
            'trading_capital_after': self.trading_capital,
            'reserve_capital': self.reserve_capital,
            'total_capital': self.trading_capital + self.reserve_capital,
            'multiplier': (self.trading_capital + self.reserve_capital) / self.initial_capital,
        })
        
        # STEP 5: Verificar milestones
        await self._check_milestones()
        
        print(f"{'='*80}\n")
        
        return trade_result
    
    # ==================== CALCULATE DYNAMIC POSITION SIZE ====================
    
    def _calculate_dynamic_position_size(self, composite_score: float) -> float:
        """Calcula posición size dinámicamente basado en score"""
        
        # Base: 3-5% del capital de trading
        base_percent = 0.03
        position = self.trading_capital * base_percent
        
        # Multiplicar por confidence (0-100 → 0.5x to 1.5x)
        confidence_multiplier = 0.5 + (composite_score / 100 * 0.5)
        position *= confidence_multiplier
        
        # Limitar máximo: nunca más del 20% del capital
        max_position = self.trading_capital * 0.20
        position = min(position, max_position)
        
        # Limitar mínimo: nunca menos que $5
        min_position = 5
        position = max(position, min_position)
        
        return position
    
    # ==================== SIMULATE TRADE ====================
    
    def _simulate_trade(self, symbol: str, position_size: float, 
                       score: float) -> Dict:
        """Simula resultado de trade"""
        
        # 75% de probabilidad de ganar
        import random
        
        is_win = random.random() < 0.75
        
        if is_win:
            # Ganancia promedio +60%, varía según score
            gain_percent = 0.40 + (score / 100 * 0.40)  # 40-80%
            gain_amount = position_size * gain_percent
            status = 'win'
        else:
            # Pérdida -20%
            gain_amount = -position_size * 0.20
            status = 'loss'
        
        print(f"Trade Result: {status.upper()}")
        print(f"Gain/Loss: ${gain_amount:+,.2f} ({gain_amount/position_size*100:+.1f}%)\n")
        
        return {
            'symbol': symbol,
            'position_size': position_size,
            'gain_amount': gain_amount,
            'status': status,
        }
    
    # ==================== APPLY REINVESTMENT ====================
    
    def _apply_reinvestment(self, trade_result: Dict, symbol: str):
        """Aplica reinversión automática"""
        
        gain_amount = trade_result['gain_amount']
        
        rates = self.reinvest_rates[self.reinvestment_strategy]
        reinvest_rate = rates['reinvest']
        reserve_rate = rates['reserve']
        
        # Dividir ganancias
        to_reinvest = gain_amount * reinvest_rate
        to_reserve = gain_amount * reserve_rate
        
        # Actualizar capitales
        self.trading_capital += to_reinvest
        self.reserve_capital += to_reserve
        
        print(f"Reinvestment Applied ({self.reinvestment_strategy}):")
        print(f"  Reinvested: ${to_reinvest:+,.2f} ({reinvest_rate*100:.0f}%)")
        print(f"  Reserved: ${to_reserve:+,.2f} ({reserve_rate*100:.0f}%)")
        print(f"  New Trading Capital: ${self.trading_capital:,.2f}")
        print(f"  Total Capital: ${self.trading_capital + self.reserve_capital:,.2f}\n")
    
    # ==================== CHECK MILESTONES ====================
    
    async def _check_milestones(self):
        """Detecta hitos alcanzados (2x, 5x, 10x)"""
        
        total_capital = self.trading_capital + self.reserve_capital
        multiplier = total_capital / self.initial_capital
        
        # Hitos
        hitos = [1.5, 2.0, 3.0, 5.0, 10.0]
        
        for hito in hitos:
            if multiplier >= hito:
                # Verificar si ya fue alertado
                already_alerted = any(
                    m['multiplier'] == hito 
                    for m in self.milestone_alerts
                )
                
                if not already_alerted:
                    mensaje = f"🎉 MILESTONE REACHED: {hito:.0f}x ({total_capital/self.initial_capital*100:.0f}% gain)"
                    print(f"\n{mensaje}\n")
                    
                    self.milestone_alerts.append({
                        'timestamp': datetime.now().isoformat(),
                        'multiplier': hito,
                        'capital': total_capital,
                    })
    
    # ==================== GET MONTHLY SUMMARY ====================
    
    def get_monthly_summary(self) -> Dict:
        """Retorna resumen del mes actual"""
        
        current_month = datetime.now().month
        month_trades = [t for t in self.trade_log 
                       if datetime.fromisoformat(t['timestamp']).month == current_month]
        
        if not month_trades:
            return {
                'month': current_month,
                'trades': 0,
                'gains': 0,
                'capital': self.trading_capital,
            }
        
        total_gain = sum(t['result'] for t in month_trades)
        wins = sum(1 for t in month_trades if t['status'] == 'win')
        
        return {
            'month': current_month,
            'trades': len(month_trades),
            'wins': wins,
            'total_gain': total_gain,
            'capital': self.trading_capital,
            'multiplier': (self.trading_capital + self.reserve_capital) / self.initial_capital,
        }
    
    # ==================== SHOW STATS ====================
    
    def show_stats(self):
        """Muestra estadísticas completas"""
        
        total_capital = self.trading_capital + self.reserve_capital
        
        print(f"\n{'='*80}")
        print(f"📊 COMPOUND BOT STATISTICS")
        print(f"{'='*80}\n")
        
        print(f"Strategy: {self.reinvestment_strategy.upper()}")
        print(f"Network: {self.network}\n")
        
        print(f"Capital inicial:      ${self.initial_capital:>12,.2f}")
        print(f"Capital trading:      ${self.trading_capital:>12,.2f}")
        print(f"Capital reserved:     ${self.reserve_capital:>12,.2f}")
        print(f"{'─'*80}")
        print(f"Capital total:        ${total_capital:>12,.2f}\n")
        
        gain = total_capital - self.initial_capital
        roi = (gain / self.initial_capital) * 100
        multiplier = total_capital / self.initial_capital
        
        print(f"Ganancia total:       ${gain:>12,.2f}")
        print(f"ROI:                  {roi:>12.1f}%")
        print(f"Multiplicador:        {multiplier:>12.2f}x\n")
        
        if self.trade_log:
            wins = sum(1 for t in self.trade_log if t['status'] == 'win')
            win_rate = (wins / len(self.trade_log)) * 100
            
            print(f"Trades ejecutados:    {len(self.trade_log):>12}")
            print(f"Trades ganados:       {wins:>12}")
            print(f"Win rate:             {win_rate:>12.1f}%\n")
        
        if self.milestone_alerts:
            print(f"Hitos alcanzados:")
            for m in self.milestone_alerts:
                print(f"  {m['multiplier']:.0f}x - ${m['capital']:,.2f}")
        
        print(f"\n{'='*80}\n")


# ==================== DEMO ====================

async def main():
    print("="*80)
    print("COMPOUND BOT INTEGRATION v1.0")
    print("Bot con reinversión automática integrada")
    print("="*80)
    
    # Crear bot
    bot = CompoundBot(
        initial_capital=500,
        reinvestment_strategy='moderate',
        network='polygon'
    )
    
    print(f"\nBot creado con capital inicial: ${bot.initial_capital}\n")
    
    # Simular algunos trades
    trades = [
        ('PUMP', 85),
        ('MOON', 75),
        ('SAFE', 60),  # Bajo score, posición pequeña
        ('DOGE', 90),  # Alto score, posición grande
        ('SHIB', 70),
    ]
    
    for symbol, score in trades:
        await bot.execute_trade_with_compounding(symbol, score)
    
    # Mostrar estadísticas
    bot.show_stats()
    
    print("✅ Compound bot integration complete!")


if __name__ == '__main__':
    asyncio.run(main())

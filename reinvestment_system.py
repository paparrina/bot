#!/usr/bin/env python3
"""
FOMO Bot - Automatic Reinvestment System v1.0
Reinversión automática de ganancias con efecto compuesto

Cómo funciona:
1. Trade gana $10
2. 90% se reinvierte ($9)
3. Próximo trade es más grande
4. Ganancias componen exponencialmente
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict


# ==================== REINVESTMENT MANAGER ====================

class ReinvestmentManager:
    """Gestiona reinversión automática de ganancias"""
    
    def __init__(self, initial_capital: float, strategy: str = 'moderate'):
        """
        Inicializa manager
        
        strategy:
          'conservative': reinvierte 80%, guarda 20% (seguro)
          'moderate': reinvierte 90%, guarda 10% (balance)
          'aggressive': reinvierte 95%, guarda 5% (riesgo alto)
        """
        
        self.initial_capital = initial_capital
        self.trading_capital = initial_capital
        self.reserve_capital = 0
        self.strategy = strategy
        self.trade_history = []
        self.milestone_history = []
        
        # Configuración por estrategia
        self.reinvestment_rates = {
            'conservative': {
                'reinvest': 0.80,  # Reinvierte 80%
                'reserve': 0.20,   # Guarda 20%
                'description': 'Muy seguro - Guarda dinero regularmente'
            },
            'moderate': {
                'reinvest': 0.90,
                'reserve': 0.10,
                'description': 'Balanceado - Ganancia y seguridad'
            },
            'aggressive': {
                'reinvest': 0.95,
                'reserve': 0.05,
                'description': 'Agresivo - Máximo crecimiento'
            },
        }
    
    # ==================== PROCESS TRADE ====================
    
    def process_trade(self, trade_result: Dict) -> Dict:
        """
        Procesa resultado de trade
        
        trade_result: {
            'symbol': 'PUMP',
            'position_size': 30,
            'gain_percent': 150,  # +150%
            'status': 'win',
        }
        """
        
        position_size = trade_result['position_size']
        gain_percent = trade_result['gain_percent'] / 100  # 1.50 para +150%
        
        # Calcular ganancia real
        gain_amount = position_size * gain_percent
        
        # Si es pérdida
        if 'loss' in trade_result['status']:
            loss_percent = abs(trade_result['gain_percent']) / 100
            gain_amount = -position_size * loss_percent
        
        # REINVERSIÓN AUTOMÁTICA
        reinvest_rate = self.reinvestment_rates[self.strategy]['reinvest']
        reserve_rate = self.reinvestment_rates[self.strategy]['reserve']
        
        to_reinvest = gain_amount * reinvest_rate
        to_reserve = gain_amount * reserve_rate
        
        # Actualizar capitales
        self.trading_capital += to_reinvest
        self.reserve_capital += to_reserve
        
        # Guardar en historial
        trade_record = {
            'timestamp': datetime.now().isoformat(),
            'symbol': trade_result['symbol'],
            'position_size': position_size,
            'gain_amount': gain_amount,
            'status': trade_result['status'],
            'reinvested': to_reinvest,
            'reserved': to_reserve,
            'trading_capital': self.trading_capital,
            'reserve_capital': self.reserve_capital,
            'total_capital': self.trading_capital + self.reserve_capital,
        }
        
        self.trade_history.append(trade_record)
        
        return trade_record
    
    # ==================== GET POSITION SIZE ====================
    
    def get_position_size(self, confidence_score: float) -> float:
        """
        Calcula posición size basado en:
        1. Capital disponible
        2. Score de confianza
        3. Histórico de ganancias
        """
        
        # Base: 2-5% del capital de trading
        base_percent = 0.03  # 3%
        position = self.trading_capital * base_percent
        
        # Ajustar por confidence score (0-100)
        # Score bajo = posición pequeña
        # Score alto = posición grande
        confidence_multiplier = confidence_score / 100  # 0.0 a 1.0
        
        position *= (0.5 + (confidence_multiplier * 0.5))  # Entre 0.5x y 1.5x
        
        # Ajustar por tendencia (si ganando consistentemente, sube posición)
        recent_wins = sum(1 for t in self.trade_history[-10:] 
                         if t['gain_amount'] > 0) if self.trade_history else 0
        
        if recent_wins >= 7:  # 70%+ de últimos 10 trades ganaron
            position *= 1.2  # +20% a posición
        elif recent_wins <= 3:  # 30% o menos ganaron
            position *= 0.8  # -20% a posición
        
        return position
    
    # ==================== CHECK MILESTONES ====================
    
    def check_milestones(self) -> List[Dict]:
        """Detecta hitos alcanzados (ej: 2x capital)"""
        
        milestones = []
        total_capital = self.trading_capital + self.reserve_capital
        
        multiplication = total_capital / self.initial_capital
        
        # Hitos automáticos
        hitos = {
            1.5: '🟡 1.5x (50% ganancia)',
            2.0: '🟢 2x (100% ganancia - DUPLICADO!)',
            3.0: '🟢 3x (200% ganancia)',
            5.0: '🚀 5x (400% ganancia)',
            10.0: '🚀 10x (900% ganancia - DÉCUPLE!)',
        }
        
        for hito, descripcion in hitos.items():
            if multiplication >= hito:
                # Verificar si ya fue registrado
                already_logged = any(
                    m['multiplier'] == hito 
                    for m in self.milestone_history
                )
                
                if not already_logged:
                    milestone = {
                        'timestamp': datetime.now().isoformat(),
                        'multiplier': hito,
                        'description': descripcion,
                        'total_capital': total_capital,
                        'gain_amount': total_capital - self.initial_capital,
                        'trades_to_reach': len(self.trade_history),
                    }
                    
                    self.milestone_history.append(milestone)
                    milestones.append(milestone)
        
        return milestones
    
    # ==================== SHOW STATS ====================
    
    def show_stats(self):
        """Muestra estadísticas de reinversión"""
        
        total_capital = self.trading_capital + self.reserve_capital
        multiplication = total_capital / self.initial_capital
        
        print(f"\n{'='*80}")
        print(f"💰 REINVESTMENT MANAGER STATISTICS")
        print(f"{'='*80}\n")
        
        print(f"Estrategia: {self.strategy.upper()}")
        print(f"({self.reinvestment_rates[self.strategy]['description']})\n")
        
        print(f"Capital inicial:      ${self.initial_capital:>12,.2f}")
        print(f"Capital de trading:   ${self.trading_capital:>12,.2f}")
        print(f"Capital de reserva:   ${self.reserve_capital:>12,.2f}")
        print(f"{'─'*80}")
        print(f"Capital total:        ${total_capital:>12,.2f}")
        print(f"\nGanancia total:       ${total_capital - self.initial_capital:>12,.2f}")
        print(f"Multiplicador:        {multiplication:>12.2f}x")
        print(f"ROI:                  {((total_capital - self.initial_capital) / self.initial_capital) * 100:>12.1f}%\n")
        
        if self.trade_history:
            wins = sum(1 for t in self.trade_history if t['gain_amount'] > 0)
            total = len(self.trade_history)
            win_rate = (wins / total) * 100
            
            print(f"Trades ejecutados:    {total:>12}")
            print(f"Trades ganados:       {wins:>12}")
            print(f"Win rate:             {win_rate:>12.1f}%\n")
        
        # Mostrar hitos alcanzados
        if self.milestone_history:
            print(f"Hitos alcanzados:")
            for milestone in self.milestone_history:
                print(f"  {milestone['description']} " +
                      f"(en {milestone['trades_to_reach']} trades)")
        
        print(f"\n{'='*80}\n")


# ==================== COMPOUND CALCULATOR ====================

class CompoundCalculator:
    """Calcula efecto compuesto a lo largo del tiempo"""
    
    @staticmethod
    def calculate_compound_effect(
        initial_capital: float,
        monthly_net_return: float,  # ej: 0.50 para +50%
        months: int = 12,
        reinvestment_rate: float = 0.90,
    ) -> Dict:
        """
        Calcula crecimiento con compounding
        
        monthly_net_return: retorno neto mensual
          (ej: 0.50 = +50%, 0.75 = +75%, etc)
        """
        
        capital = initial_capital
        history = [{'month': 0, 'capital': capital}]
        
        for month in range(1, months + 1):
            # Gain mensual
            monthly_gain = capital * monthly_net_return
            
            # Reinversión
            to_reinvest = monthly_gain * reinvestment_rate
            
            # Capital aumenta
            capital += to_reinvest
            
            history.append({'month': month, 'capital': capital})
        
        return {
            'initial': initial_capital,
            'final': capital,
            'total_gain': capital - initial_capital,
            'multiplier': capital / initial_capital,
            'roi_percent': ((capital - initial_capital) / initial_capital) * 100,
            'history': history,
        }
    
    @staticmethod
    def compare_with_vs_without_compounding(
        initial_capital: float,
        monthly_return: float,
        months: int = 12
    ) -> Dict:
        """Compara con y sin reinversión"""
        
        # SIN reinversión
        without = initial_capital + (initial_capital * monthly_return * months)
        
        # CON reinversión
        with_compound = CompoundCalculator.calculate_compound_effect(
            initial_capital, monthly_return, months, 1.0
        )
        
        difference = with_compound['final'] - without
        
        return {
            'initial': initial_capital,
            'without_compounding': without,
            'with_compounding': with_compound['final'],
            'difference': difference,
            'extra_gain_percent': (difference / without) * 100,
        }


# ==================== DEMO ====================

if __name__ == '__main__':
    print("="*80)
    print("AUTOMATIC REINVESTMENT SYSTEM")
    print("Efecto compuesto en trading")
    print("="*80)
    
    # 1. REINVESTMENT MANAGER
    print("\n1️⃣ REINVESTMENT MANAGER")
    print("-" * 80)
    
    manager = ReinvestmentManager(initial_capital=500, strategy='moderate')
    
    # Simular algunos trades
    trades = [
        {'symbol': 'PUMP', 'position_size': 20, 'gain_percent': 150, 'status': 'win'},
        {'symbol': 'MOON', 'position_size': 20, 'gain_percent': 100, 'status': 'win'},
        {'symbol': 'SAFE', 'position_size': 20, 'gain_percent': -20, 'status': 'loss'},
        {'symbol': 'DOGE', 'position_size': 25, 'gain_percent': 200, 'status': 'win'},
        {'symbol': 'SHIB', 'position_size': 25, 'gain_percent': 50, 'status': 'win'},
    ]
    
    for trade in trades:
        result = manager.process_trade(trade)
        print(f"Trade {trade['symbol']:6} | Gain: {trade['gain_percent']:+4.0f}% | " +
              f"Capital ahora: ${result['total_capital']:,.2f}")
        
        # Verificar hitos
        milestones = manager.check_milestones()
        for m in milestones:
            print(f"  🎉 {m['description']}")
    
    manager.show_stats()
    
    # 2. COMPOUND EFFECT COMPARISON
    print("\n2️⃣ COMPOUNDING VS NO COMPOUNDING")
    print("-" * 80)
    
    comparison = CompoundCalculator.compare_with_vs_without_compounding(
        initial_capital=500,
        monthly_return=0.60,  # +60% mensual (conservador)
        months=12
    )
    
    print(f"Capital inicial: ${comparison['initial']:,.2f}")
    print(f"\nSIN reinversión:")
    print(f"  Ganancias mensuales de 60% sin reinvertir")
    print(f"  Capital final: ${comparison['without_compounding']:,.2f}")
    print(f"\nCON reinversión (COMPOUNDING):")
    print(f"  Ganancias mensuales reinvertidas automáticamente")
    print(f"  Capital final: ${comparison['with_compounding']:,.2f}")
    print(f"\n💰 DIFERENCIA: ${comparison['difference']:,.2f}")
    print(f"   ({comparison['extra_gain_percent']:.1f}% más con compounding!)")
    
    # 3. GROWTH OVER TIME
    print("\n3️⃣ GROWTH PROJECTION (12 MESES)")
    print("-" * 80)
    
    result = CompoundCalculator.calculate_compound_effect(
        initial_capital=500,
        monthly_net_return=0.60,
        months=12,
    )
    
    print(f"Inicial: ${result['initial']:,.2f}")
    print(f"Final: ${result['final']:,.2f}")
    print(f"Multiplicador: {result['multiplier']:.1f}x")
    print(f"ROI: {result['roi_percent']:.1f}%")
    
    print("\nCrecimiento por mes:")
    for entry in result['history'][::3]:  # Cada 3 meses
        print(f"  Mes {entry['month']:2d}: ${entry['capital']:>12,.2f}")
    
    print("\n✅ Reinvestment system ready!")

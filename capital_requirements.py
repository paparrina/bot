#!/usr/bin/env python3
"""
FOMO Bot - Capital Requirements & Compound Growth Strategy v1.0

¿Cuánto dinero necesitas?
¿Cuánto ganas con efecto compuesto?
¿Cuál es el plan óptimo?
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass


# ==================== CAPITAL REQUIREMENTS ====================

@dataclass
class CapitalScenario:
    """Escenario de capital"""
    name: str
    initial_capital: float
    monthly_trades: int
    win_rate: float
    avg_win: float
    avg_loss: float
    reinvestment_percent: float
    position_size: float


class CapitalRequirements:
    """Analiza requisitos de capital y crecimiento"""
    
    # Mínimo recomendado por estrategia
    MINIMUMS = {
        'ultra_conservative': 50,      # $50 - ultra bajo riesgo
        'conservative': 100,            # $100 - bajo riesgo
        'moderate': 500,                # $500 - riesgo moderado
        'aggressive': 1000,             # $1000 - riesgo alto
        'professional': 5000,           # $5000 - profesional
    }
    
    # Máximo recomendado por estrategia
    MAXIMUMS = {
        'ultra_conservative': 200,
        'conservative': 1000,
        'moderate': 5000,
        'aggressive': 10000,
        'professional': 100000,
    }
    
    def __init__(self):
        self.scenarios = self._create_scenarios()
    
    def _create_scenarios(self) -> List[CapitalScenario]:
        """Crea diferentes escenarios de capital"""
        
        return [
            # ULTRA CONSERVATIVE - $50
            CapitalScenario(
                name="Ultra Conservative ($50)",
                initial_capital=50,
                monthly_trades=3,           # Pocos trades, muy selectivos
                win_rate=0.80,              # 80% (muy exigente)
                avg_win=1.50,               # +50% por trade
                avg_loss=0.85,              # -15% por trade
                reinvestment_percent=0.80, # Reinvierte 80%
                position_size=15,           # $15 por trade
            ),
            
            # CONSERVATIVE - $100
            CapitalScenario(
                name="Conservative ($100)",
                initial_capital=100,
                monthly_trades=5,
                win_rate=0.75,              # 75%
                avg_win=1.50,               # +50%
                avg_loss=0.85,
                reinvestment_percent=0.85,
                position_size=20,
            ),
            
            # MODERATE - $500
            CapitalScenario(
                name="Moderate ($500)",
                initial_capital=500,
                monthly_trades=8,
                win_rate=0.75,
                avg_win=1.60,               # +60% (mejor selección)
                avg_loss=0.80,              # -20%
                reinvestment_percent=0.90,
                position_size=30,
            ),
            
            # AGGRESSIVE - $1000
            CapitalScenario(
                name="Aggressive ($1000)",
                initial_capital=1000,
                monthly_trades=10,
                win_rate=0.72,              # 72% (más riesgo)
                avg_win=1.75,               # +75%
                avg_loss=0.75,              # -25%
                reinvestment_percent=0.95,
                position_size=50,
            ),
            
            # PROFESSIONAL - $5000
            CapitalScenario(
                name="Professional ($5000)",
                initial_capital=5000,
                monthly_trades=15,
                win_rate=0.70,              # 70%
                avg_win=2.00,               # +100%
                avg_loss=0.70,              # -30%
                reinvestment_percent=1.00, # Reinvierte todo
                position_size=100,
            ),
        ]
    
    # ==================== RECOMENDACIONES ====================
    
    def get_recommendation(self, capital: float) -> Dict:
        """Retorna recomendación según capital"""
        
        print(f"\n{'='*80}")
        print(f"💰 CAPITAL RECOMMENDATION ANALYSIS")
        print(f"{'='*80}\n")
        
        print(f"Tu capital disponible: ${capital:,.2f}\n")
        
        # Encontrar recomendación
        if capital < 50:
            recommendation = {
                'verdict': '❌ INSUFFICIENT',
                'message': 'Necesitas mínimo $50',
                'action': 'Ahorra más o comienza con paper trading',
                'strategy': 'ultra_conservative',
            }
        elif capital < 100:
            recommendation = {
                'verdict': '🟡 MINIMAL',
                'message': 'Funciona pero con riesgo alto',
                'action': 'Sé muy selectivo, solo los mejores trades',
                'strategy': 'ultra_conservative',
            }
        elif capital < 500:
            recommendation = {
                'verdict': '🟢 GOOD',
                'message': 'Capital suficiente para empezar bien',
                'action': 'Sigue estrategia conservative',
                'strategy': 'conservative',
            }
        elif capital < 1000:
            recommendation = {
                'verdict': '🟢 VERY GOOD',
                'message': 'Capital excelente para rentabilidad',
                'action': 'Sigue estrategia moderate',
                'strategy': 'moderate',
            }
        else:
            recommendation = {
                'verdict': '🟢 OPTIMAL',
                'message': 'Capital profesional',
                'action': 'Sigue estrategia aggressive/professional',
                'strategy': 'aggressive',
            }
        
        print(f"Veredicto: {recommendation['verdict']}")
        print(f"Mensaje: {recommendation['message']}")
        print(f"Acción: {recommendation['action']}")
        
        return recommendation
    
    # ==================== SHOW ALL SCENARIOS ====================
    
    def show_all_scenarios(self):
        """Muestra todos los escenarios"""
        
        print(f"\n{'='*80}")
        print(f"📊 CAPITAL SCENARIOS COMPARISON")
        print(f"{'='*80}\n")
        
        for scenario in self.scenarios:
            print(f"\n{scenario.name}")
            print(f"{'─'*80}")
            print(f"  Capital inicial: ${scenario.initial_capital:,.2f}")
            print(f"  Trades/mes: {scenario.monthly_trades}")
            print(f"  Win rate: {scenario.win_rate*100:.0f}%")
            print(f"  Ganancia promedio: {(scenario.avg_win-1)*100:+.0f}%")
            print(f"  Pérdida promedio: {(scenario.avg_loss-1)*100:+.0f}%")
            print(f"  Position size: ${scenario.position_size}")
            print(f"  Reinvestimiento: {scenario.reinvestment_percent*100:.0f}%")
            
            # Calcular ganancia mensual
            wins = scenario.monthly_trades * scenario.win_rate
            losses = scenario.monthly_trades * (1 - scenario.win_rate)
            
            monthly_gain = (wins * scenario.position_size * scenario.avg_win) - \
                          (losses * scenario.position_size * scenario.avg_loss)
            
            roi_monthly = (monthly_gain / scenario.initial_capital) * 100
            
            print(f"\n  Ganancia mensual esperada: ${monthly_gain:+,.2f}")
            print(f"  ROI mensual: {roi_monthly:+.1f}%")
    
    # ==================== GROWTH PROJECTION ====================
    
    def project_growth(self, scenario: CapitalScenario, months: int = 12) -> Dict:
        """Proyecta crecimiento durante X meses"""
        
        capital = scenario.initial_capital
        history = [{'month': 0, 'capital': capital}]
        
        for month in range(1, months + 1):
            # Calcular ganancia del mes
            wins = scenario.monthly_trades * scenario.win_rate
            losses = scenario.monthly_trades * (1 - scenario.win_rate)
            
            monthly_gain = (wins * scenario.position_size * scenario.avg_win) - \
                          (losses * scenario.position_size * scenario.avg_loss)
            
            # Aplicar reinversión
            capital += monthly_gain * scenario.reinvestment_percent
            
            history.append({
                'month': month,
                'capital': capital,
                'monthly_gain': monthly_gain,
            })
        
        return {
            'scenario': scenario.name,
            'initial': scenario.initial_capital,
            'final': capital,
            'total_gain': capital - scenario.initial_capital,
            'roi': ((capital - scenario.initial_capital) / scenario.initial_capital) * 100,
            'history': history,
        }


# ==================== COMPOUND GROWTH STRATEGY ====================

class CompoundGrowthStrategy:
    """Estrategia de reinversión con efecto compuesto"""
    
    def __init__(self, initial_capital: float, strategy: str = 'moderate'):
        """
        Inicializa estrategia
        
        strategy: 'conservative', 'moderate', 'aggressive'
        """
        
        self.initial_capital = initial_capital
        self.strategy = strategy
        self.capital = initial_capital
        self.trades = []
        
        # Configuración por estrategia
        self.config = {
            'conservative': {
                'reinvest_percent': 0.80,    # Reinvierte 80% de ganancias
                'keep_reserve': 0.20,        # Guarda 20% de emergencia
                'position_size_percent': 0.03,  # 3% del capital por trade
                'monthly_trades': 5,
                'win_rate': 0.75,
            },
            'moderate': {
                'reinvest_percent': 0.90,
                'keep_reserve': 0.10,
                'position_size_percent': 0.04,
                'monthly_trades': 8,
                'win_rate': 0.75,
            },
            'aggressive': {
                'reinvest_percent': 0.95,
                'keep_reserve': 0.05,
                'position_size_percent': 0.05,
                'monthly_trades': 10,
                'win_rate': 0.72,
            },
        }
    
    # ==================== SIMULATE YEAR OF TRADING ====================
    
    def simulate_year(self) -> Dict:
        """Simula un año completo de trading"""
        
        config = self.config[self.strategy]
        capital = self.initial_capital
        monthly_history = []
        
        print(f"\n{'='*80}")
        print(f"📈 COMPOUND GROWTH SIMULATION - {self.strategy.upper()}")
        print(f"Initial Capital: ${capital:,.2f}")
        print(f"{'='*80}\n")
        
        for month in range(1, 13):
            month_trades = []
            month_gain = 0
            
            # Simular trades del mes
            for trade in range(config['monthly_trades']):
                position_size = capital * config['position_size_percent']
                
                # 75% de los trades ganan
                if trade < (config['monthly_trades'] * config['win_rate']):
                    # WIN: +60% promedio
                    gain = position_size * 0.60
                else:
                    # LOSS: -20% promedio
                    gain = -position_size * 0.20
                
                month_gain += gain
                month_trades.append({
                    'position_size': position_size,
                    'result': gain,
                })
            
            # Aplicar reinversión
            reinvest = month_gain * config['reinvest_percent']
            capital += reinvest
            
            # Guardar dinero no reinvertido como reserve
            reserve = month_gain * config['keep_reserve']
            
            monthly_history.append({
                'month': month,
                'trades_count': config['monthly_trades'],
                'wins': int(config['monthly_trades'] * config['win_rate']),
                'month_gain': month_gain,
                'reinvested': reinvest,
                'reserve': reserve,
                'capital_after': capital,
            })
            
            # Print monthly
            if month % 3 == 0 or month == 1:
                print(f"Mes {month:2d}: ${capital:>12,.2f} | Ganancia: {month_gain:>+8,.2f} | " +
                      f"ROI mes: {(month_gain/self.initial_capital)*100:>6.1f}%")
        
        print()
        
        return {
            'strategy': self.strategy,
            'initial_capital': self.initial_capital,
            'final_capital': capital,
            'total_gain': capital - self.initial_capital,
            'roi_percent': ((capital - self.initial_capital) / self.initial_capital) * 100,
            'monthly_history': monthly_history,
        }
    
    # ==================== SHOW PROJECTION ====================
    
    def show_projection(self, result: Dict):
        """Muestra proyección de crecimiento"""
        
        print(f"{'='*80}")
        print(f"🎯 COMPOUND GROWTH RESULTS")
        print(f"{'='*80}\n")
        
        print(f"Estrategia: {result['strategy'].upper()}")
        print(f"Capital inicial: ${result['initial_capital']:,.2f}")
        print(f"Capital final (1 año): ${result['final_capital']:,.2f}")
        print(f"Ganancia total: ${result['total_gain']:,.2f}")
        print(f"ROI anual: {result['roi_percent']:+.1f}%")
        
        # Análisis
        multiplication = result['final_capital'] / result['initial_capital']
        print(f"\nTu dinero se multiplicó por: {multiplication:.2f}x")
        
        if result['roi_percent'] > 1000:
            print(f"🚀 EXPONENCIAL - Dinero se multiplicó más de 10 veces")
        elif result['roi_percent'] > 500:
            print(f"🚀 MUY ALTO - Dinero se multiplicó más de 5 veces")
        elif result['roi_percent'] > 200:
            print(f"✅ EXCELENTE - Dinero se multiplicó más de 2 veces")
        elif result['roi_percent'] > 100:
            print(f"✅ BUENO - Dinero se duplicó")
        elif result['roi_percent'] > 50:
            print(f"🟡 DECENTE - Ganancia significativa")
        else:
            print(f"⚠️  MODESTO - Ganancia pequeña")
        
        print(f"\n{'='*80}\n")


# ==================== REINVESTMENT STRATEGY ====================

class ReinvestmentStrategy:
    """Estrategia de reinversión automática"""
    
    def __init__(self, initial_capital: float):
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.reinvestment_log = []
    
    def calculate_position_size(self, capital: float, 
                               strategy: str = 'kelly') -> float:
        """
        Calcula tamaño de posición óptimo
        
        'kelly': Kelly criterion (matemáticamente óptimo)
        'fixed': Porcentaje fijo
        'dynamic': Basado en confianza
        """
        
        if strategy == 'kelly':
            # Kelly criterion: f = (p*b - q) / b
            # p = win_rate = 0.75
            # q = loss_rate = 0.25
            # b = ratio win/loss = 1.50/0.20 = 7.5
            
            p = 0.75
            q = 0.25
            b = 1.5 / 0.20  # ratio
            
            kelly_percent = (p * b - q) / b
            position_size = capital * kelly_percent
            
            # Kelly a veces es demasiado agresivo
            # Usar "fractional kelly" (ej: 25% de kelly)
            position_size = capital * (kelly_percent * 0.25)
        
        elif strategy == 'fixed':
            # Porcentaje fijo del capital (ej: 2-5%)
            if capital < 100:
                position_size = capital * 0.15  # 15% para muy poco capital
            elif capital < 500:
                position_size = capital * 0.10  # 10%
            elif capital < 1000:
                position_size = capital * 0.05  # 5%
            else:
                position_size = capital * 0.02  # 2% para capital grande
        
        else:  # dynamic
            # Basado en score del trade
            position_size = capital * 0.03
        
        return position_size
    
    def simulate_with_reinvestment(self, months: int = 12,
                                   monthly_trades: int = 8,
                                   win_rate: float = 0.75) -> Dict:
        """Simula trading con reinversión automática"""
        
        capital = self.initial_capital
        history = [{'month': 0, 'capital': capital, 'trades': 0, 'gains': 0}]
        
        total_trades = 0
        total_wins = 0
        total_gains = 0
        
        for month in range(1, months + 1):
            month_gains = 0
            month_trades = 0
            
            # Simular cada trade del mes
            for trade_num in range(monthly_trades):
                month_trades += 1
                total_trades += 1
                
                # Tamaño de posición (dinámico)
                position_size = self.calculate_position_size(capital)
                
                # Resultado (75% ganan +60%, 25% pierden -20%)
                if trade_num < (monthly_trades * win_rate):
                    result = position_size * 0.60  # +60%
                    total_wins += 1
                else:
                    result = -position_size * 0.20  # -20%
                
                month_gains += result
            
            # AQUÍ SUCEDE LA MAGIA: Reinversión
            # En lugar de sacar dinero, lo reinvertimos
            capital += month_gains
            total_gains += month_gains
            
            history.append({
                'month': month,
                'capital': capital,
                'trades': monthly_trades,
                'gains': month_gains,
                'capital_multiplier': capital / self.initial_capital,
            })
        
        return {
            'initial': self.initial_capital,
            'final': capital,
            'total_gain': capital - self.initial_capital,
            'roi_percent': ((capital - self.initial_capital) / self.initial_capital) * 100,
            'total_trades': total_trades,
            'total_wins': total_wins,
            'win_rate': (total_wins / total_trades) * 100,
            'monthly_history': history,
        }


# ==================== DEMO ====================

if __name__ == '__main__':
    print("="*80)
    print("CAPITAL REQUIREMENTS & COMPOUND GROWTH STRATEGY")
    print("="*80)
    
    # 1. SHOW REQUIREMENTS
    print("\n1️⃣ CAPITAL REQUIREMENTS")
    print("-" * 80)
    
    req = CapitalRequirements()
    req.show_all_scenarios()
    
    # 2. RECOMMENDATION
    print("\n2️⃣ YOUR RECOMMENDATION")
    print("-" * 80)
    
    your_capital = 500  # Cambiar según tu capital
    recommendation = req.get_recommendation(your_capital)
    
    # 3. GROWTH PROJECTION
    print("\n3️⃣ GROWTH PROJECTION (1 year)")
    print("-" * 80)
    
    # Buscar escenario matching
    scenario = None
    for s in req.scenarios:
        if s.initial_capital == your_capital:
            scenario = s
            break
    
    if scenario:
        projection = req.project_growth(scenario, months=12)
        print(f"\n{scenario.name}")
        print(f"Capital final: ${projection['final']:,.2f}")
        print(f"ROI: {projection['roi']:+.1f}%")
    
    # 4. COMPOUND STRATEGY
    print("\n4️⃣ COMPOUND GROWTH WITH REINVESTMENT")
    print("-" * 80)
    
    for strategy in ['conservative', 'moderate', 'aggressive']:
        compound = CompoundGrowthStrategy(your_capital, strategy)
        result = compound.simulate_year()
        
        print(f"\n{strategy.upper()}:")
        print(f"  Inicial: ${result['initial_capital']:,.2f}")
        print(f"  Final: ${result['final_capital']:,.2f}")
        print(f"  Ganancia: ${result['total_gain']:,.2f}")
        print(f"  ROI: {result['roi_percent']:+.1f}%")
    
    print("\n✅ Analysis complete!")

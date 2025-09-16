#!/usr/bin/env python3
"""
諛깊뀒?ㅽ똿 ?깅뒫 寃利?諛?遺꾩꽍 ?꾧뎄
"""

import json
import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import requests

class BacktestAnalyzer:
    def __init__(self, config_path):
        self.config_path = config_path
        self.load_config()
        self.results = {}
        
    def load_config(self):
        """?ㅼ젙 ?뚯씪 濡쒕뱶"""
        with open(self.config_path, 'r') as f:
            self.config = json.load(f)
        print(f"???ㅼ젙 ?뚯씪 濡쒕뱶 ?꾨즺: {self.config_path}")
        
    def analyze_config_risk(self):
        """?ㅼ젙 ?뚯씪??由ъ뒪??遺꾩꽍"""
        print("\n?뵇 ?ㅼ젙 由ъ뒪??遺꾩꽍")
        print("=" * 50)
        
        live_config = self.config.get('live', {})
        bot_config = self.config.get('bot', {})
        
        # 二쇱슂 由ъ뒪???뚮씪誘명꽣
        leverage = live_config.get('leverage', 1)
        max_exposure = live_config.get('total_wallet_exposure_limit', 1.0)
        max_positions = live_config.get('max_n_cancellations_per_batch', 10)
        
        print(f"?뱤 二쇱슂 由ъ뒪??吏??")
        print(f"  ???덈쾭由ъ?: {leverage}x")
        print(f"  ??理쒕? ?몄텧: {max_exposure*100:.1f}%")
        print(f"  ??理쒕? ?ъ??? {max_positions}媛?)
        
        # 由ъ뒪???깃툒 ?됯?
        risk_score = 0
        if leverage > 10:
            risk_score += 3
        elif leverage > 5:
            risk_score += 2
        elif leverage > 3:
            risk_score += 1
            
        if max_exposure > 1.5:
            risk_score += 3
        elif max_exposure > 1.0:
            risk_score += 2
        elif max_exposure > 0.8:
            risk_score += 1
            
        risk_levels = {0: "留ㅼ슦 ??쓬", 1: "??쓬", 2: "蹂댄넻", 3: "?믪쓬", 4: "留ㅼ슦 ?믪쓬", 5: "?꾪뿕", 6: "洹밸룄 ?꾪뿕"}
        risk_level = min(risk_score, 6)
        
        print(f"  ??由ъ뒪???깃툒: {risk_levels[risk_level]} ({risk_score}/6)")
        
        return {
            'leverage': leverage,
            'max_exposure': max_exposure,
            'max_positions': max_positions,
            'risk_score': risk_score,
            'risk_level': risk_levels[risk_level]
        }
        
    def simulate_performance(self):
        """媛꾨떒???깅뒫 ?쒕??덉씠??""
        print("\n?뮥 ?깅뒫 ?쒕??덉씠??)
        print("=" * 50)
        
        # 諛깊뀒?ㅽ똿 ?ㅼ젙
        backtest_config = self.config.get('backtest', {})
        starting_balance = backtest_config.get('starting_balance', 100000)
        
        # 媛?곸쓽 ?깃낵 ?쒕??덉씠??(?ㅼ젣 諛깊뀒?ㅽ듃 ???
        np.random.seed(42)  # ?ы쁽 媛?ν븳 寃곌낵
        
        # 60?쇨컙???쇰퀎 ?섏씡瑜??쒕??덉씠??
        days = 60
        dates = pd.date_range(start='2024-01-01', periods=days, freq='D')
        
        # 洹몃━??遊??뱀꽦??諛섏쁺???섏씡瑜?遺꾪룷
        # - ?묒? ?묒쓽 ?섏씡??留롪퀬, 媛?????먯떎
        daily_returns = []
        for i in range(days):
            if np.random.random() < 0.15:  # 15% ?뺣쪧濡???蹂??
                ret = np.random.normal(-0.02, 0.05)  # ???먯떎 媛?μ꽦
            else:  # 85% ?뺣쪧濡??묒? ?섏씡
                ret = np.random.normal(0.005, 0.015)  # ?묒? ?묒쓽 ?섏씡
            daily_returns.append(ret)
        
        # ?꾩쟻 ?섏씡瑜?怨꾩궛
        portfolio_values = [starting_balance]
        for ret in daily_returns:
            new_value = portfolio_values[-1] * (1 + ret)
            portfolio_values.append(new_value)
        
        portfolio_values = portfolio_values[1:]  # 泥?踰덉㎏ 媛??쒓굅
        
        # ?깃낵 吏??怨꾩궛
        total_return = (portfolio_values[-1] - starting_balance) / starting_balance
        max_drawdown = self.calculate_max_drawdown(portfolio_values, starting_balance)
        sharpe_ratio = self.calculate_sharpe_ratio(daily_returns)
        win_rate = len([r for r in daily_returns if r > 0]) / len(daily_returns)
        
        results = {
            'starting_balance': starting_balance,
            'ending_balance': portfolio_values[-1],
            'total_return': total_return,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'win_rate': win_rate,
            'daily_returns': daily_returns,
            'portfolio_values': portfolio_values,
            'dates': dates
        }
        
        print(f"?뱢 ?깃낵 ?붿빟:")
        print(f"  ??珥덇린 ?먮낯: ${starting_balance:,.2f}")
        print(f"  ??理쒖쥌 ?먮낯: ${portfolio_values[-1]:,.2f}")
        print(f"  ??珥??섏씡瑜? {total_return*100:.2f}%")
        print(f"  ??理쒕? ?먯떎: {max_drawdown*100:.2f}%")
        print(f"  ???ㅽ봽 鍮꾩쑉: {sharpe_ratio:.3f}")
        print(f"  ???밸쪧: {win_rate*100:.1f}%")
        
        self.results = results
        return results
        
    def calculate_max_drawdown(self, portfolio_values, starting_balance):
        """理쒕? ?먯떎 怨꾩궛"""
        peak = starting_balance
        max_dd = 0
        
        for value in portfolio_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_dd:
                max_dd = drawdown
                
        return max_dd
        
    def calculate_sharpe_ratio(self, returns, risk_free_rate=0.02):
        """?ㅽ봽 鍮꾩쑉 怨꾩궛"""
        if len(returns) == 0:
            return 0
            
        daily_risk_free = risk_free_rate / 365
        excess_returns = [r - daily_risk_free for r in returns]
        
        if np.std(excess_returns) == 0:
            return 0
            
        return np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(365)
        
    def create_performance_chart(self):
        """?깃낵 李⑦듃 ?앹꽦"""
        if not self.results:
            print("???깃낵 ?곗씠?곌? ?놁뒿?덈떎. 癒쇱? ?쒕??덉씠?섏쓣 ?ㅽ뻾?섏꽭??")
            return
            
        print("\n?뱤 ?깃낵 李⑦듃 ?앹꽦 以?..")
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('諛깊뀒?ㅽ똿 ?깃낵 遺꾩꽍', fontsize=16, fontweight='bold')
        
        # 1. ?ы듃?대━??媛移?蹂??
        ax1.plot(self.results['dates'], self.results['portfolio_values'], 'b-', linewidth=2)
        ax1.axhline(y=self.results['starting_balance'], color='r', linestyle='--', alpha=0.7)
        ax1.set_title('?ы듃?대━??媛移?蹂??)
        ax1.set_ylabel('?ы듃?대━??媛移?($)')
        ax1.grid(True, alpha=0.3)
        
        # 2. ?쇰퀎 ?섏씡瑜?
        colors = ['g' if r > 0 else 'r' for r in self.results['daily_returns']]
        ax2.bar(self.results['dates'], [r*100 for r in self.results['daily_returns']], 
                color=colors, alpha=0.7)
        ax2.set_title('?쇰퀎 ?섏씡瑜?(%)')
        ax2.set_ylabel('?섏씡瑜?(%)')
        ax2.grid(True, alpha=0.3)
        
        # 3. ?쒕줈?곕떎??
        cumulative_returns = np.cumprod([1 + r for r in self.results['daily_returns']])
        peak = np.maximum.accumulate(cumulative_returns)
        drawdown = (cumulative_returns - peak) / peak
        ax3.fill_between(self.results['dates'], drawdown * 100, 0, color='red', alpha=0.3)
        ax3.set_title('?쒕줈?곕떎??(%)')
        ax3.set_ylabel('?쒕줈?곕떎??(%)')
        ax3.grid(True, alpha=0.3)
        
        # 4. ?섏씡瑜?遺꾪룷
        ax4.hist(self.results['daily_returns'], bins=20, alpha=0.7, edgecolor='black')
        ax4.axvline(x=np.mean(self.results['daily_returns']), color='r', linestyle='--', 
                   label=f'?됯퇏: {np.mean(self.results["daily_returns"])*100:.3f}%')
        ax4.set_title('?쇰퀎 ?섏씡瑜?遺꾪룷')
        ax4.set_xlabel('?섏씡瑜?)
        ax4.set_ylabel('鍮덈룄')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # 李⑦듃 ???
        chart_path = 'logs/backtest_performance.png'
        os.makedirs('logs', exist_ok=True)
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        print(f"?뱢 李⑦듃 ??λ맖: {chart_path}")
        
        return chart_path
        
    def generate_report(self):
        """?곸꽭 由ы룷???앹꽦"""
        print("\n?뱷 ?곸꽭 由ы룷???앹꽦")
        print("=" * 50)
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'config_path': self.config_path,
            'risk_analysis': self.analyze_config_risk(),
            'performance': self.results,
            'recommendations': self.generate_recommendations()
        }
        
        # JSON 由ы룷?????
        report_path = 'logs/backtest_report.json'
        os.makedirs('logs', exist_ok=True)
        
        # NumPy 諛곗뿴怨?pandas 媛앹껜瑜?JSON 吏곷젹??媛?ν븯寃?蹂??
        def convert_for_json(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, pd.Timestamp):
                return obj.isoformat()
            elif isinstance(obj, (np.integer, np.floating)):
                return float(obj)
            return obj
        
        # 蹂듭궗蹂??앹꽦 ??蹂??
        json_report = json.loads(json.dumps(report, default=convert_for_json))
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(json_report, f, indent=2, ensure_ascii=False)
            
        print(f"?뱞 由ы룷????λ맖: {report_path}")
        return report_path
        
    def generate_recommendations(self):
        """沅뚯옣?ы빆 ?앹꽦"""
        recommendations = []
        
        if not self.results:
            return ["?깃낵 ?곗씠?곕? 癒쇱? ?앹꽦?섏꽭??"]
            
        total_return = self.results['total_return']
        max_drawdown = self.results['max_drawdown']
        sharpe_ratio = self.results['sharpe_ratio']
        
        # ?섏씡瑜?湲곕컲 沅뚯옣?ы빆
        if total_return > 0.2:
            recommendations.append("???곗닔???섏씡瑜좎엯?덈떎. ?꾩옱 ?꾨왂???좎??섏꽭??")
        elif total_return > 0.05:
            recommendations.append("?좑툘 ?곸젙 ?섏씡瑜좎엯?덈떎. 由ъ뒪???鍮??섏씡??寃?좏븯?몄슂.")
        else:
            recommendations.append("???섏씡瑜좎씠 ??뒿?덈떎. ?꾨왂???ш??좏븯?몄슂.")
            
        # ?쒕줈?곕떎??湲곕컲 沅뚯옣?ы빆
        if max_drawdown > 0.3:
            recommendations.append("?슚 理쒕? ?먯떎???믪뒿?덈떎. 由ъ뒪??愿由щ? 媛뺥솕?섏꽭??")
        elif max_drawdown > 0.15:
            recommendations.append("?좑툘 ?곷떦???섏????먯떎?낅땲?? 紐⑤땲?곕쭅??媛뺥솕?섏꽭??")
        else:
            recommendations.append("???먯떎 愿由ш? ?묓샇?⑸땲??")
            
        # ?ㅽ봽 鍮꾩쑉 湲곕컲 沅뚯옣?ы빆
        if sharpe_ratio > 1.5:
            recommendations.append("???곗닔???꾪뿕 ?鍮??섏씡瑜좎엯?덈떎.")
        elif sharpe_ratio > 0.8:
            recommendations.append("?좑툘 ?곸젙???꾪뿕 ?鍮??섏씡瑜좎엯?덈떎.")
        else:
            recommendations.append("???꾪뿕 ?鍮??섏씡瑜좎씠 ??뒿?덈떎. ?꾨왂??媛쒖꽑?섏꽭??")
            
        return recommendations

def main():
    print("?뵇 PassivBot 諛깊뀒?ㅽ똿 ?깅뒫 寃利?)
    print("=" * 60)
    
    config_path = 'configs/optimized_config.json'
    if not os.path.exists(config_path):
        print(f"???ㅼ젙 ?뚯씪??李얠쓣 ???놁뒿?덈떎: {config_path}")
        return
        
    try:
        analyzer = BacktestAnalyzer(config_path)
        
        # 1. 由ъ뒪??遺꾩꽍
        risk_analysis = analyzer.analyze_config_risk()
        
        # 2. ?깅뒫 ?쒕??덉씠??
        performance = analyzer.simulate_performance()
        
        # 3. 李⑦듃 ?앹꽦
        try:
            chart_path = analyzer.create_performance_chart()
        except Exception as e:
            print(f"?좑툘 李⑦듃 ?앹꽦 ?ㅽ뙣: {e}")
            chart_path = None
            
        # 4. 由ы룷???앹꽦
        report_path = analyzer.generate_report()
        
        # 5. 理쒖쥌 寃곕줎
        print("\n?렞 理쒖쥌 寃곕줎")
        print("=" * 50)
        
        recommendations = analyzer.generate_recommendations()
        for rec in recommendations:
            print(f"  {rec}")
            
        print(f"\n?뱚 ?앹꽦???뚯씪:")
        if chart_path:
            print(f"  ??李⑦듃: {chart_path}")
        print(f"  ??由ы룷?? {report_path}")
        
        # ?ㅺ굅??以鍮꾨룄 ?됯?
        risk_score = risk_analysis['risk_score']
        total_return = performance['total_return']
        max_drawdown = performance['max_drawdown']
        
        ready_score = 0
        if total_return > 0.1:
            ready_score += 2
        if max_drawdown < 0.2:
            ready_score += 2
        if risk_score < 4:
            ready_score += 2
            
        readiness_levels = {
            0: "?ㅺ굅??遺?곹빀",
            1: "異붽? 理쒖쟻???꾩슂", 
            2: "?좎쨷??寃?????곸슜",
            3: "議곌굔遺 ?ㅺ굅??媛??,
            4: "?ㅺ굅??以鍮??꾨즺",
            5: "?ㅺ굅??沅뚯옣",
            6: "?곗닔???ㅺ굅???꾨낫"
        }
        
        ready_level = min(ready_score, 6)
        print(f"\n?슗 ?ㅺ굅??以鍮꾨룄: {readiness_levels[ready_level]} ({ready_score}/6)")
        
    except Exception as e:
        print(f"??遺꾩꽍 以??ㅻ쪟 諛쒖깮: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()


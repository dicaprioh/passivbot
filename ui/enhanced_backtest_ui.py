"""
Enhanced Backtest UI with Investment Parameters
怨좊룄?붾맂 諛깊뀒?ㅽ듃 UI - ?ъ옄 ?뚮씪誘명꽣 ?ы븿
"""
import streamlit as st
import requests
import time
import json
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

# ?섏씠吏 ?ㅼ젙
# Helper: safely coerce a value to int or float for Streamlit numeric widgets
def _coerce_number(value, default=None, to_type=float):
    if value is None:
        return default
    try:
        if isinstance(value, dict) and 'value' in value:
            value = value['value']
        if isinstance(value, (int, float)):
            return to_type(value)
        if isinstance(value, str):
            v = value.replace(',', '')
            return to_type(float(v))
        return to_type(value)
    except Exception:
        return default

def render_enhanced_backtest():
    st.set_page_config(
        page_title="PassivBot Enhanced Backtest",
        page_icon="?뱤",
        layout="wide",
        initial_sidebar_state="expanded"
    )

# ?ㅽ????ㅼ젙
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    
    .metric-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    
    .risk-warning {
        background-color: #ff6b6b;
        padding: 1rem;
        border-radius: 5px;
        color: white;
        font-weight: bold;
        margin: 1rem 0;
    }
    
    .success-box {
        background-color: #51cf66;
        padding: 1rem;
        border-radius: 5px;
        color: white;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# 硫붿씤 ?ㅻ뜑
    st.markdown('<h1 class="main-header">?? Enhanced PassivBot Backtest</h1>', unsafe_allow_html=True)

# API ?쒕쾭 URL
    API_BASE_URL = "http://127.0.0.1:8009"

    def test_api_connection():
        """API ?쒕쾭 ?곌껐 ?뚯뒪??""
        try:
            response = requests.get(f"{API_BASE_URL}/health", timeout=5)
            return response.status_code == 200
        except:
            return False

# ?ъ씠?쒕컮 - ?ъ옄 ?ㅼ젙
    st.sidebar.markdown("## ?뮥 ?ъ옄 ?ㅼ젙")

# 湲곕낯 ?ㅼ젙
with st.sidebar.expander("?뱥 湲곕낯 諛깊뀒?ㅽ듃 ?ㅼ젙", expanded=True):
    symbol = st.text_input("?щ낵", value="BTC", help="BTC, ETH, SOL ??)
    trading_type = st.radio("嫄곕옒 ???, ["futures", "spot"], horizontal=True)
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("?쒖옉??, value=pd.to_datetime("2024-01-01"))
    with col2:
        end_date = st.date_input("醫낅즺??, value=pd.to_datetime("2024-12-31"))

# ?먮낯 愿由??ㅼ젙
with st.sidebar.expander("?뮥 ?먮낯 愿由?, expanded=True):
    initial_capital = st.number_input(
        "珥덇린 ?ъ옄湲?(USD)", 
        min_value=100.0, 
        max_value=1000000.0, 
    value=_coerce_number(st.session_state.get('initial_capital', 10000.0), default=10000.0, to_type=float), 
        step=1000.0,
        help="諛깊뀒?ㅽ듃???ъ슜??珥덇린 ?먮낯湲?
    )
    
    leverage = st.slider(
        "?덈쾭由ъ?", 
        min_value=1, 
        max_value=125, 
        value=_coerce_number(st.session_state.get('leverage', 1), default=1, to_type=int), 
        help="?믪? ?덈쾭由ъ????믪? 由ъ뒪?щ? ?섎??⑸땲??
    )
    
    # ?덈쾭由ъ? 寃쎄퀬
    if leverage > 10:
        st.sidebar.markdown(
            '<div class="risk-warning">?좑툘 ?믪? ?덈쾭由ъ? 二쇱쓽!</div>', 
            unsafe_allow_html=True
        )

# ?ы닾???꾨왂
with st.sidebar.expander("?봽 ?ы닾???꾨왂", expanded=True):
    reinvestment_strategy = st.selectbox(
        "?ы닾??諛⑹떇",
        ["fixed", "percentage", "compound"],
        format_func=lambda x: {
            "fixed": "怨좎젙湲덉븸 ?ы닾??,
            "percentage": "鍮꾩쑉 ?ы닾??,
            "compound": "蹂듬━ ?ы닾??
        }[x]
    )
    
    if reinvestment_strategy == "fixed":
        reinvestment_amount = st.number_input("?ы닾??湲덉븸 (USD)", value=_coerce_number(st.session_state.get('reinvestment_amount', 10000.0), default=10000.0, to_type=float), step=1000.0)
    elif reinvestment_strategy == "percentage":
        reinvestment_amount = st.slider("?ы닾??鍮꾩쑉 (%)", 1.0, 100.0, _coerce_number(st.session_state.get('reinvestment_amount_pct', 50.0), default=50.0, to_type=float), 5.0)
    else:
        reinvestment_amount = 100.0  # 蹂듬━??100%
        st.info("蹂듬━ ?ы닾?? 紐⑤뱺 ?섏씡???먮룞 ?ы닾??)

# 由ъ뒪??愿由?
with st.sidebar.expander("??由ъ뒪??愿由?, expanded=True):
    max_position_risk = st.slider(
        "?ъ??섎떦 理쒕? 由ъ뒪??(%)", 
        0.5, 10.0, _coerce_number(st.session_state.get('max_position_risk', 2.0), default=2.0, to_type=float), 0.5,
        help="媛??ъ??섏뿉??媛먯닔??理쒕? 由ъ뒪??
    )
    
    max_total_risk = st.slider(
        "珥??ы듃?대━??由ъ뒪??(%)", 
        1.0, 50.0, _coerce_number(st.session_state.get('max_total_risk', 10.0), default=10.0, to_type=float), 1.0,
        help="?꾩껜 ?ы듃?대━?ㅼ쓽 理쒕? 由ъ뒪??
    )
    
    stop_loss_pct = st.slider(
        "?먯젅留?鍮꾩쑉 (%)", 
        1.0, 20.0, _coerce_number(st.session_state.get('stop_loss_pct', 5.0), default=5.0, to_type=float), 0.5,
        help="?먯젅留ㅻ? ?ㅽ뻾???먯떎 鍮꾩쑉"
    )

# 嫄곕옒 鍮꾩슜
with st.sidebar.expander("?뮯 嫄곕옒 鍮꾩슜", expanded=False):
    trading_fee = st.number_input(
        "嫄곕옒 ?섏닔猷?(%)", 
        0.0, 1.0, _coerce_number(st.session_state.get('trading_fee', 0.1), default=0.1, to_type=float), 0.01,
        help="嫄곕옒???섏닔猷뚯쑉"
    )
    
    slippage = st.number_input(
        "?щ━?쇱? (%)", 
        0.0, 1.0, _coerce_number(st.session_state.get('slippage', 0.05), default=0.05, to_type=float), 0.01,
        help="?쒖옣 異⑷꺽?쇰줈 ?명븳 媛寃?李⑥씠"
    )

# 怨좉툒 ?ㅼ젙
with st.sidebar.expander("?숋툘 怨좉툒 ?ㅼ젙", expanded=False):
    enable_compound_interest = st.checkbox("蹂듬━ 怨꾩궛 ?쒖꽦??, value=True)
    rebalance_frequency = st.selectbox(
        "由щ갭?곗떛 二쇨린",
        ["daily", "weekly", "monthly"],
        format_func=lambda x: {"daily": "?쇰퀎", "weekly": "二쇰퀎", "monthly": "?붾퀎"}[x]
    )

# 硫붿씤 ?곸뿭
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("## ?렞 諛깊뀒?ㅽ듃 ?ㅽ뻾")
    
    # API ?곌껐 ?곹깭
    if test_api_connection():
        st.markdown('<div class="success-box">??API ?쒕쾭 ?곌껐 ?뺤긽</div>', unsafe_allow_html=True)
    else:
        st.error("??API ?쒕쾭???곌껐?????놁뒿?덈떎. ?쒕쾭瑜??뺤씤?댁＜?몄슂.")
        st.stop()

with col2:
    st.markdown("## ?뱤 ?덉긽 ?섏씡瑜?)
    
    # 媛꾨떒???덉긽 怨꾩궛
    expected_base_return = 8.0  # 湲곕낯 8% ?곗닔?듬쪧
    leveraged_return = expected_base_return * leverage
    risk_adjusted_return = leveraged_return * (1 - max_total_risk / 100)
    
    st.metric(
        "?덉긽 ?곗닔?듬쪧", 
        f"{risk_adjusted_return:.1f}%",
        delta=f"?덈쾭由ъ? {leverage}x ?곸슜"
    )
    
    expected_final_capital = initial_capital * (1 + risk_adjusted_return / 100)
    profit = expected_final_capital - initial_capital
    
    st.metric(
        "?덉긽 理쒖쥌 ?먮낯", 
        f"${expected_final_capital:,.0f}",
        delta=f"+${profit:,.0f}"
    )

# 諛깊뀒?ㅽ듃 ?ㅽ뻾
if st.button("?? 諛깊뀒?ㅽ듃 ?ㅽ뻾", type="primary", use_container_width=True):
    # 媛꾨떒???대씪?댁뼵???ъ씠??寃利?
    if trading_type == "spot" and leverage > 1:
        st.error("?ㅽ뙚 嫄곕옒?먯꽌???덈쾭由ъ?瑜?1蹂대떎 ?ш쾶 ?ㅼ젙?????놁뒿?덈떎. ?덈쾭由ъ?瑜?1濡??ㅼ젙?섍굅??嫄곕옒 ??낆쓣 'futures'濡?蹂寃쏀븯?몄슂.")
    else:
        # 諛깊뀒?ㅽ듃 ?붿껌 ?곗씠??
        backtest_data = {
        "symbol": symbol,
        "config_path": "configs/template.json",
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "exchange": "okx",
        "user": "user1",
        "passphrase": "",
        "trading_type": trading_type,
        "initial_capital": initial_capital,
        "leverage": leverage,
        "reinvestment_strategy": reinvestment_strategy,
        "reinvestment_amount": reinvestment_amount,
        "max_position_risk": max_position_risk,
        "max_total_risk": max_total_risk,
        "stop_loss_pct": stop_loss_pct,
        "trading_fee": trading_fee,
        "slippage": slippage,
        "enable_compound_interest": enable_compound_interest,
        "rebalance_frequency": rebalance_frequency
    }
        try:
            with st.spinner("諛깊뀒?ㅽ듃瑜??쒖옉?섎뒗 以?.."):
                response = requests.post(f"{API_BASE_URL}/backtest/start", json=backtest_data)

            if response.status_code == 200:
                try:
                    result = response.json()
                except Exception:
                    st.error(f"???쒕쾭 ?묐떟(JSON) ?댁꽍 ?ㅽ뙣: {response.text}")
                else:
                    if result.get("success"):
                        st.session_state.task_id = result["task_id"]
                        st.success(f"??諛깊뀒?ㅽ듃媛 ?쒖옉?섏뿀?듬땲?? (ID: {result['task_id']})")

                        # ?ㅼ젙 ?붿빟 ?쒖떆
                        with st.expander("?뱥 諛깊뀒?ㅽ듃 ?ㅼ젙 ?붿빟", expanded=True):
                            col1, col2, col3 = st.columns(3)

                            with col1:
                                st.write("**嫄곕옒 ?ㅼ젙**")
                                st.write(f"?щ낵: {result.get('symbol')}")
                                st.write(f"嫄곕옒 ??? {trading_type.upper()}")
                                st.write(f"湲곌컙: {start_date} ~ {end_date}")

                            with col2:
                                financial = result.get('financial_setup', {})
                                st.write("**?먮낯 愿由?*")
                                st.write(f"珥덇린 ?먮낯: {financial.get('initial_capital')}")
                                st.write(f"?덈쾭由ъ?: {financial.get('leverage')}")
                                st.write(f"?ъ????ш린: {financial.get('position_size')}")

                            with col3:
                                st.write("**由ъ뒪??愿由?*")
                                st.write(f"理쒕? 由ъ뒪?? {financial.get('max_risk')}")
                                st.write(f"?먯젅留? {stop_loss_pct}%")
                                st.write(f"嫄곕옒 ?섏닔猷? {trading_fee}%")

                        st.rerun()
                    else:
                        # Show the full server response to aid debugging
                        st.error(f"??諛깊뀒?ㅽ듃 ?쒖옉 ?ㅽ뙣: {result}")
            else:
                st.error(f"??API ?몄텧 ?ㅽ뙣: {response.status_code} - {response.text}")

        except Exception as e:
            st.error(f"???ㅻ쪟 諛쒖깮: {str(e)}")

# 諛깊뀒?ㅽ듃 吏꾪뻾 ?곹솴 紐⑤땲?곕쭅
if hasattr(st.session_state, 'task_id'):
    st.markdown("---")
    st.markdown("## ?뱢 諛깊뀒?ㅽ듃 吏꾪뻾 ?곹솴")
    
    # ?곹깭 ?뺤씤???꾪븳 而⑦뀒?대꼫
    status_container = st.container()
    progress_container = st.container()
    result_container = st.container()
    
    # ?먮룞 ?덈줈怨좎묠 ?ㅼ젙
    auto_refresh = st.checkbox("?먮룞 ?덈줈怨좎묠", value=True)
    
    if auto_refresh:
        try:
            # ?곹깭 ?뺤씤
            status_response = requests.get(f"{API_BASE_URL}/backtest/status/{st.session_state.task_id}")
            
            if status_response.status_code == 200:
                status_data = status_response.json()
                
                with status_container:
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("諛깊뀒?ㅽ듃 ID", st.session_state.task_id)
                    with col2:
                        st.metric("?곹깭", status_data["status"])
                    with col3:
                        st.metric("吏꾪뻾瑜?, f"{status_data['progress']}%")
                
                with progress_container:
                    progress_bar = st.progress(status_data["progress"] / 100)
                    st.write(status_data["message"])
                
                # 以묎컙 寃곌낵 ?쒖떆
                if "intermediate_metrics" in status_data:
                    metrics = status_data["intermediate_metrics"]
                    
                    st.markdown("### ?뱤 ?ㅼ떆媛??깃낵")
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric(
                            "?꾩옱 ?먮낯",
                            f"${metrics['current_value']:,.2f}",
                            delta=f"{metrics['total_return']:+.2f}%"
                        )
                    
                    with col2:
                        st.metric("?ㅽ봽 鍮꾩쑉", f"{metrics['sharpe_ratio']:.2f}")
                    
                    with col3:
                        st.metric("理쒕? ?숉룺", f"{metrics['max_drawdown']:.2f}%")
                    
                    with col4:
                        st.metric("嫄곕옒 鍮꾩슜", f"${metrics['trading_costs']:,.2f}")
                
                # ?꾨즺 ??寃곌낵 ?쒖떆
                if status_data["status"] == "completed":
                    result_response = requests.get(f"{API_BASE_URL}/backtest/result/{st.session_state.task_id}")
                    
                    if result_response.status_code == 200:
                        result_data = result_response.json()
                        
                        with result_container:
                            st.markdown("## ?렞 諛깊뀒?ㅽ듃 理쒖쥌 寃곌낵")
                            
                            if result_data["status"] == "completed":
                                result = result_data["result"]
                                
                                # 諛깊뀒?ㅽ듃 ?붿빟
                                st.markdown("### ?뱥 諛깊뀒?ㅽ듃 ?붿빟")
                                summary = result["backtest_summary"]
                                
                                col1, col2, col3, col4 = st.columns(4)
                                with col1:
                                    st.metric("?щ낵", summary["symbol"])
                                with col2:
                                    st.metric("嫄곕옒 ???, summary["trading_type"].upper())
                                with col3:
                                    st.metric("珥덇린 ?먮낯", f"${summary['initial_capital']:,.2f}")
                                with col4:
                                    st.metric("理쒖쥌 ?먮낯", f"${summary['final_capital']:,.2f}")
                                
                                # ?깃낵 硫뷀듃由?
                                st.markdown("### ?뱤 ?깃낵 遺꾩꽍")
                                perf = result["performance_metrics"]
                                
                                col1, col2, col3, col4 = st.columns(4)
                                with col1:
                                    st.metric(
                                        "珥??섏씡瑜?, 
                                        f"{perf['total_return_pct']:+.2f}%",
                                        delta=f"?고솚??{perf['annualized_return']:+.2f}%"
                                    )
                                with col2:
                                    st.metric("?ㅽ봽 鍮꾩쑉", f"{perf['sharpe_ratio']:.2f}")
                                with col3:
                                    st.metric("理쒕? ?숉룺", f"{perf['max_drawdown_pct']:.2f}%")
                                with col4:
                                    st.metric("移쇰쭏 鍮꾩쑉", f"{perf['calmar_ratio']:.2f}")
                                
                                # 嫄곕옒 ?듦퀎
                                st.markdown("### ?뱢 嫄곕옒 ?듦퀎")
                                trading = result["trading_statistics"]
                                
                                col1, col2, col3, col4 = st.columns(4)
                                with col1:
                                    st.metric("珥?嫄곕옒", trading["total_trades"])
                                with col2:
                                    st.metric("?밸쪧", f"{trading['win_rate_pct']:.1f}%")
                                with col3:
                                    st.metric("?섏씡 ?⑺꽣", f"{trading['profit_factor']:.2f}")
                                with col4:
                                    st.metric(
                                        "?됯퇏 ?섏씡/?먯떎", 
                                        f"{trading['avg_win']:+.2f}%",
                                        delta=f"?먯떎 {trading['avg_loss']:+.2f}%"
                                    )
                                
                                # 由ъ뒪??硫뷀듃由?
                                st.markdown("### ??由ъ뒪??遺꾩꽍")
                                risk = result["risk_metrics"]
                                
                                col1, col2, col3, col4 = st.columns(4)
                                with col1:
                                    st.metric("蹂?숈꽦", f"{risk['volatility']:.2f}%")
                                with col2:
                                    st.metric("VaR (95%)", f"{risk['var_95']:.2f}%")
                                with col3:
                                    st.metric("踰좏?", f"{risk['beta']:.2f}")
                                with col4:
                                    st.metric("BTC ?곴?愿怨?, f"{risk['correlation_btc']:.2f}")
                                
                                # 鍮꾩슜 遺꾩꽍
                                st.markdown("### ?뮯 鍮꾩슜 遺꾩꽍")
                                cost = result["cost_analysis"]
                                
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("珥?嫄곕옒 ?섏닔猷?, f"${cost['total_fees']:,.2f}")
                                with col2:
                                    st.metric("?섏닔猷??곹뼢", f"{cost['fee_impact_pct']:.2f}%")
                                with col3:
                                    st.metric("嫄곕옒???됯퇏 鍮꾩슜", f"${cost['avg_trade_cost']:.2f}")
                                
                                # ?ㅽ뻾 ?쒓컙
                                exec_time = result_data.get("execution_time", 0)
                                st.info(f"?깍툘 諛깊뀒?ㅽ듃 ?ㅽ뻾 ?쒓컙: {exec_time:.2f}珥?)
                                
                                # ?먮룞 ?덈줈怨좎묠 以묒?
                                st.session_state.auto_refresh = False
                    
                    # ?먮룞 ?덈줈怨좎묠 以묒? (?꾨즺??
                    auto_refresh = False
                    
                elif status_data["status"] == "failed":
                    st.error(f"??諛깊뀒?ㅽ듃 ?ㅽ뙣: {status_data.get('error', 'Unknown error')}")
                    auto_refresh = False
                
                # ?먮룞 ?덈줈怨좎묠???쒖꽦?붾릺???덉쑝硫?2珥????ъ떎??
                if auto_refresh and status_data["status"] == "running":
                    time.sleep(2)
                    st.rerun()
                    
        except Exception as e:
            st.error(f"???곹깭 ?뺤씤 以??ㅻ쪟: {str(e)}")

# ?명꽣
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666; font-size: 0.8rem;'>
            ?쨼 Enhanced PassivBot Backtest UI v2.0 | 
            Made with ?ㅿ툘 using Streamlit | 
            ?좑툘 ?ъ옄 沅뚯쑀媛 ?꾨떃?덈떎. ?좎쨷?섍쾶 ?ъ옄?섏꽭??
        </div>
        """, 
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    render_enhanced_backtest()


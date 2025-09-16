"""
?ъ옄?ㅼ젙 ?꾩슜 愿由??쒖뒪??
Investment Configuration Management System
"""

import streamlit as st
import json
import os
import datetime
from pathlib import Path
from symbol_manager import render_symbol_selector


# Helper: safely coerce a value to int or float for Streamlit numeric widgets
def _coerce_number(value, default=None, to_type=float):
    """Try to coerce value (which may be dict/str/etc.) to a numeric type.
    Returns default if coercion fails.
    to_type: float or int
    """
    if value is None:
        return default
    try:
        # If it's a dict with 'value' key (common from session_state), extract it
        if isinstance(value, dict) and 'value' in value:
            value = value['value']
        # If it's a streamlit DeltaGenerator or similar, leave it
        if isinstance(value, (int, float)):
            return to_type(value)
        # Strings that represent numbers
        if isinstance(value, str):
            # Remove commas
            v = value.replace(',', '')
            return to_type(float(v))
        # Other types - try direct cast
        return to_type(value)
    except Exception:
        return default

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="?ъ옄?ㅼ젙 愿由?, 
    page_icon="?뮳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ?ъ슜??移쒗솕?곸씤 ?ㅻ뜑 ?뱀뀡
st.markdown("""
<div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); padding: 2rem; border-radius: 10px; margin-bottom: 2rem;'>
    <h1 style='color: white; margin: 0; font-size: 2.5rem;'>?뮳 ?ъ옄?ㅼ젙 愿由ъ꽱??/h1>
    <p style='color: #e0e7ff; margin: 0.5rem 0 0 0; font-size: 1.2rem;'>AI 湲곕컲 ?몃젅?대뵫 ?꾨왂 ?ㅼ젙 諛?愿由?/p>
</div>
""", unsafe_allow_html=True)

# ?꾩옱 ?곹깭 ?뚮┝
current_action = st.session_state.get('action', 'dashboard')
action_descriptions = {
    'dashboard': '?뱤 ??쒕낫??- ?꾩껜 ?ㅼ젙 ?꾪솴???뺤씤?⑸땲??,
    'create_new': '?넅 ???ㅼ젙 ?앹꽦 - ?덈줈???ъ옄 ?꾨왂???ㅼ젙?⑸땲??,
    'load_existing': '?뱚 ?ㅼ젙 遺덈윭?ㅺ린 - 湲곗〈 ?ㅼ젙???좏깮?섏뿬 ?몄쭛?⑸땲??,
    'templates': '?뱤 ?쒗뵆由?媛ㅻ윭由?- 寃利앸맂 ?꾨왂 ?쒗뵆由우쓣 ?ъ슜?⑸땲??,
    'backup_management': '?뮶 諛깆뾽?쇳꽣 - ?ㅼ젙 ?뚯씪???덉쟾?섍쾶 愿由ы빀?덈떎'
}

st.info(f"?뱧 **?꾩옱 ?꾩튂:** {action_descriptions.get(current_action, '?????녿뒗 ?섏씠吏')}")

# ?ъ씠?쒕컮 - 媛쒖꽑???ㅻ퉬寃뚯씠??
with st.sidebar:
    st.markdown("""
    <div style='background: #f8fafc; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;'>
        <h3 style='color: #1e293b; margin: 0;'>占?鍮좊Ⅸ ?묒뾽</h3>
        <p style='color: #64748b; margin: 0.5rem 0 0 0; font-size: 0.9rem;'>?먰븯???묒뾽???좏깮?섏꽭??/p>
    </div>
    """, unsafe_allow_html=True)
    
    # 硫붾돱 踰꾪듉?ㅼ쓣 ??吏곴??곸쑝濡?援ъ꽦
    menu_options = [
        ("?뱤", "dashboard", "??쒕낫??, "?꾩껜 ?꾪솴 蹂닿린"),
        ("?넅", "create_new", "???ㅼ젙 留뚮뱾湲?, "泥섏쓬遺???덈줈 ?ㅼ젙"),
        ("?뱚", "load_existing", "湲곗〈 ?ㅼ젙 ?몄쭛", "??λ맂 ?ㅼ젙 ?섏젙"),
        ("?렓", "templates", "?쒗뵆由??ъ슜", "寃利앸맂 ?꾨왂 蹂듭궗"),
        ("?뮶", "backup_management", "諛깆뾽 愿由?, "?뚯씪 諛깆뾽/蹂듭썝")
    ]
    
    for icon, action_key, title, description in menu_options:
        # ?꾩옱 ?좏깮??硫붾돱 媛뺤“
        if current_action == action_key:
            button_style = "background-color: #3b82f6; color: white;"
        else:
            button_style = ""
            
        col1, col2 = st.columns([1, 4])
        with col1:
            st.markdown(f"<div style='font-size: 1.5rem; text-align: center;'>{icon}</div>", unsafe_allow_html=True)
        with col2:
            if st.button(title, key=f"nav_{action_key}", use_container_width=True, help=description):
                st.session_state['action'] = action_key
                st.rerun()
    
    st.markdown("---")
    
    # ?듦퀎 ?뱀뀡 媛쒖꽑
    st.markdown("""
    <div style='background: #f1f5f9; padding: 1rem; border-radius: 8px;'>
        <h4 style='color: #1e293b; margin: 0 0 0.5rem 0;'>?뱢 ?ㅼ젙 ?꾪솴</h4>
    </div>
    """, unsafe_allow_html=True)
    
    # ?ㅼ젙 ?뚯씪 ?듦퀎 (?꾪꽣留??곸슜)
    configs_dir = Path("configs")
    if configs_dir.exists():
        # ?ъ옄?ㅼ젙怨?愿?⑥뾾???뚯씪?ㅼ쓣 ?쒖쇅?섎뒗 ?꾪꽣留?
        excluded_files = {
            'approved_coins_pumpdump.json',
            'approved_coins_top15mcap.json', 
            'approved_coins_top20mcap.json',
            'approved_coins_top23mcap.json',
            'favorite_symbols.json',
            'symbol_cache.json',
            'system_settings.json',
            'security_template.json'
        }
        
        # ?쒖쇅???⑦꽩??
        excluded_patterns = [
            'copy_*_approved_coins_*.json',
            'approved_coins_*.json',
            '*_cache.json',
            'symbol_*.json',
        ]
        
        config_files = []
        all_json_files = list(configs_dir.glob("*.json"))
        
        for config_file in all_json_files:
            # ?쒖쇅 ?뚯씪 紐⑸줉???덈뒗吏 ?뺤씤
            if config_file.name in excluded_files:
                continue
                
            # ?쒖쇅 ?⑦꽩怨??쇱튂?섎뒗吏 ?뺤씤
            should_exclude = False
            for pattern in excluded_patterns:
                if config_file.match(pattern):
                    should_exclude = True
                    break
            
            if should_exclude:
                continue
                
            # ?뚯씪 ?댁슜???뺤씤?섏뿬 ?ъ옄?ㅼ젙 ?뚯씪?몄? 寃利?
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                # ?ъ옄?ㅼ젙 ?뚯씪??媛?몄빞 ???꾩닔 ?ㅻ뱾 ?뺤씤
                required_keys = ['symbol', 'exchange']
                if not all(key in config_data for key in required_keys):
                    continue
                    
                config_files.append(config_file)
                
            except (json.JSONDecodeError, Exception):
                continue
        
        # ?듦퀎 ?쒖떆瑜????쒓컖?곸쑝濡?媛쒖꽑
        col1, col2 = st.columns(2)
        with col1:
            st.metric("?뮳 ?ㅼ젙 ?뚯씪", len(config_files), help="?좏슚???ъ옄 ?ㅼ젙 ?뚯씪 媛쒖닔")
        with col2:
            active_configs = len([f for f in config_files if 'paper_trading' not in str(f)])
            st.metric("?뵦 ?쒖꽦 ?ㅼ젙", active_configs, help="?ㅼ젣 嫄곕옒???ㅼ젙 ?뚯씪")
        
        if config_files:
            latest_file = max(config_files, key=lambda x: x.stat().st_mtime)
            st.metric("??理쒓렐 ?섏젙", latest_file.name[:15] + "...", help=f"?꾩껜 ?대쫫: {latest_file.name}")
            
            # ?꾨왂 ???遺꾪룷
            strategy_counts = {}
            for config_file in config_files:
                try:
                    with open(config_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    strategy_type = data.get('strategy', {}).get('type', 'Unknown')
                    strategy_counts[strategy_type] = strategy_counts.get(strategy_type, 0) + 1
                except:
                    continue
            
            if strategy_counts:
                st.markdown("**?뱤 ?꾨왂 遺꾪룷**")
                for strategy, count in strategy_counts.items():
                    st.write(f"??{strategy}: {count}媛?)
    else:
        st.metric("?ъ옄?ㅼ젙 ?뚯씪", 0)
        st.warning("?좑툘 configs ?대뜑媛 ?놁뒿?덈떎.")

# 硫붿씤 而⑦뀗痢??곸뿭
def display_config_editor(config_path, config_data):
    """媛쒖꽑???ㅼ젙 ?몄쭛湲??쒖떆"""
    
    # ?몄쭛湲??ㅻ뜑
    st.markdown("""
    <div style='background: #f8fafc; padding: 1rem; border-radius: 8px; border-left: 4px solid #3b82f6; margin-bottom: 1rem;'>
        <h4 style='margin: 0; color: #1e293b;'>?륅툘 ?ъ옄?ㅼ젙 ?몄쭛湲?/h4>
        <p style='margin: 0.5rem 0 0 0; color: #64748b;'>JSON 吏곸젒 ?몄쭛 ?먮뒗 GUI瑜??듯븳 ?ъ슫 ?ㅼ젙??媛?ν빀?덈떎</p>
    </div>
    """, unsafe_allow_html=True)
    
    # ?ㅼ젙 誘몃━蹂닿린 (媛꾨떒???뺣낫)
    with st.expander("?뱥 ?꾩옱 ?ㅼ젙 ?붿빟", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("嫄곕옒 ?щ낵", config_data.get('symbol', 'N/A'))
        with col2:
            st.metric("嫄곕옒??, config_data.get('exchange', 'N/A'))
        with col3:
            st.metric("嫄곕옒 ???, config_data.get('trading_type', 'N/A'))
        with col4:
            balance = config_data.get('balance', 0)
            st.metric("?붽퀬", f"${balance:,.0f}" if balance else "N/A")
    
    # ??쑝濡?援ъ꽦 - ??吏곴??곸씤 ?대쫫怨??꾩씠肄?
    tab1, tab2, tab3, tab4 = st.tabs([
        "?럾截??ъ슫 ?ㅼ젙", 
        "?뱷 怨좉툒 ?몄쭛", 
        "占??ㅼ젙 遺꾩꽍", 
        "?㎦ ?뚯뒪??
    ])
    
    with tab1:
        # GUI 湲곕컲 ?몄쭛??泥?踰덉㎏ ??쑝濡??대룞 (??吏곴???
        st.markdown("### ?렞 湲곕낯 嫄곕옒 ?ㅼ젙")
        
        # ?щ낵 ?좏깮湲??듯빀
        current_symbol = config_data.get('symbol', 'BTC-USDT-SWAP')
        current_trading_type = config_data.get('trading_type', 'futures')
        
        with st.container():
            st.markdown("#### ?뮥 嫄곕옒 ?щ낵 ?좏깮")
            selected_symbol, selected_trading_type = render_symbol_selector(
                key_prefix="config_edit",
                default_trading_type=current_trading_type,
                default_symbol=current_symbol
            )
        
        # ?좏깮??媛믩뱾???몄뀡 ?곹깭?????
        if selected_symbol:
            st.session_state[f"gui_symbol_selected"] = selected_symbol
            st.session_state[f"gui_trading_type_selected"] = selected_trading_type
        
        st.markdown("---")
        
        # 湲곕낯 ?ㅼ젙??
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("##### ?뱢 嫄곕옒 ?뺣낫")
            symbol = st.text_input(
                "嫄곕옒 ?щ낵", 
                value=st.session_state.get(f"gui_symbol_selected", config_data.get('symbol', '')), 
                key="gui_symbol",
                help="嫄곕옒??肄붿씤 ?щ낵 (?? BTCUSDT)"
            )
            exchange_options = ['binance', 'okx', 'bybit', 'bitget', 'hyperliquid']
            current_exchange = config_data.get('exchange', 'okx')
            exchange_index = exchange_options.index(current_exchange) if current_exchange in exchange_options else 1
            
            exchange = st.selectbox(
                "嫄곕옒??, 
                options=exchange_options,
                index=exchange_index,
                key="gui_exchange",
                help="?ъ슜???뷀샇?뷀룓 嫄곕옒??
            )
            
            with col3:
                if st.button("Reset JSON", key="reset_json"):
                    st.rerun()

        with tab3:
            # Config overview
            st.markdown("### Bot / Config overview")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown("##### Basic info")
                st.metric("Symbol", config_data.get('symbol', 'N/A'))
                st.metric("Exchange", config_data.get('exchange', 'N/A'))
                st.metric("Trading type", config_data.get('trading_type', 'N/A'))

            with col2:
                st.markdown("##### Capital")
                balance = config_data.get('balance', 0)
                leverage = config_data.get('leverage', 1)
                st.metric("Balance", f"${balance:,.2f}" if balance else "N/A")
                st.metric("Leverage", f"{leverage}x" if leverage else "N/A")

                if balance and leverage:
                    effective_capital = balance * leverage
                    st.metric("Effective capital", f"${effective_capital:,.2f}")

            with col3:
                st.markdown("##### Risk settings")
                if 'risk_management' in config_data:
                    risk_config = config_data['risk_management']
                    max_risk = risk_config.get('max_position_risk', 0)
                    stop_loss = risk_config.get('stop_loss', 0)

                    st.metric("Max position risk", f"{max_risk}%" if max_risk else "N/A")
                    st.metric("Stop loss", f"{stop_loss}%" if stop_loss else "N/A")

                    if balance and max_risk:
                        risk_amount = balance * (max_risk / 100)
                        st.metric("Risk amount", f"${risk_amount:,.2f}")

            # Config completeness
            st.markdown("---")
            st.markdown("### Configuration completeness")

            required_fields = ['symbol', 'exchange', 'trading_type', 'balance', 'leverage']
            optional_fields = ['strategy', 'risk_management', 'notifications']

            completion_score = 0
            total_fields = len(required_fields) + len(optional_fields)

            st.markdown("##### Required fields")
            for field in required_fields:
                if field in config_data and config_data[field]:
                    st.success(f"{field} present")
                    completion_score += 1
                else:
                    st.error(f"{field} (missing)")

            st.markdown("##### Optional fields")
            for field in optional_fields:
                if field in config_data and config_data[field]:
                    st.success(f"{field} present")
                    completion_score += 1
                else:
                    st.warning(f"Optional {field} missing")

            completion_percentage = (completion_score / total_fields) * 100
            st.progress(completion_percentage / 100)
            st.write(f"**Completion {completion_percentage:.0f}%**")

        with tab4:
            # Backtest / risk tools
            st.markdown("### Backtest / Risk tools")
            st.info("Utilities to simulate strategies and risk scenarios.")

            if st.button("Run backtest", key="run_backtest"):
                st.warning("Backtest launched (simulation only).")

            if st.button("Run risk simulation", key="risk_simulation"):
                balance = config_data.get('balance', 10000)
                max_risk = config_data.get('risk_management', {}).get('max_position_risk', 2)

                st.markdown("##### Risk results")
                worst_case_loss = balance * (max_risk / 100)
                st.metric("Worst-case loss", f"${worst_case_loss:.2f}")

                remaining_balance = balance - worst_case_loss
                st.metric("Remaining balance", f"${remaining_balance:.2f}")

                loss_percentage = (worst_case_loss / balance) * 100
                st.write(f"**Estimated loss percentage: {loss_percentage:.1f}%**")

            progress = 0
            total_fields = len(required_fields) + len(optional_fields)

            for field in required_fields:
                if field in config_data and config_data[field]:
                    progress += 1
                    st.success(f"{field}: {config_data[field]}")
                else:
                    st.error(f"{field}: missing or invalid")

            for field in optional_fields:
                if field in config_data and config_data[field]:
                    progress += 1
                    st.success(f"{field}: provided")
                else:
                    st.warning(f"Optional {field}: not provided")

            completion_rate = (progress / total_fields) * 100
            st.progress(completion_rate / 100)
            st.metric("Completion rate", f"{completion_rate:.1f}%")
            paper_trading = st.checkbox(
                "Paper trading",
                value=trading_mode_data.get('paper_trading', True),
                key="gui_paper_trading",
                help="Use a simulated paper trading account for testing."
            )

            if paper_trading:
                st.success("Paper trading enabled: simulated balances will be used.")
                paper_balance = st.number_input(
                    "Paper balance",
                    value=_coerce_number(trading_mode_data.get('paper_balance', 100000.0), default=100000.0, to_type=float),
                    min_value=1000.0,
                    key="gui_paper_balance"
                )
            else:
                st.warning("Live trading selected: real funds and orders will be used.")

        with col2:
            st.markdown("##### Order settings")
            notifications_data = config_data.get('notifications', {})
            
            notifications_enabled = st.checkbox(
                "Enable notifications",
                value=notifications_data.get('enabled', True),
                key="gui_notifications"
            )
            
            if notifications_enabled:
                profit_alerts = st.checkbox(
                    "?섏씡 ?뚮┝", 
                    value=notifications_data.get('profit_alerts', True),
                    key="gui_profit_alerts"
                )
                loss_alerts = st.checkbox(
                    "?먯떎 ?뚮┝", 
                    value=notifications_data.get('loss_alerts', True),
                    key="gui_loss_alerts"
                )
        
        # ???踰꾪듉?????덉뿉 ?꾧쾶
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("?뮶 ?ㅼ젙 ???諛??곸슜", key="apply_gui_settings", type="primary", use_container_width=True):
                # GUI ?ㅼ젙??JSON?쇰줈 蹂??
                gui_config = {
                    "symbol": symbol,
                    "exchange": exchange,
                    "trading_type": trading_type,
                    "balance": balance,
                    "leverage": leverage,
                    "strategy": {
                        "type": strategy_type,
                        "grid_spacing": grid_spacing / 100,
                        "position_size": position_size / 100,
                        "entry_rules": {
                            "price_deviation": 0.02,
                            "volume_threshold": 1000
                        },
                        "exit_rules": {
                            "profit_target": profit_target / 100,
                            "max_holding_time": "24h"
                        }
                    },
                    "risk_management": {
                        "max_position_risk": max_risk,
                        "stop_loss": stop_loss,
                        "max_drawdown": 10.0,
                        "position_sizing": "percentage"
                    },
                    "notifications": {
                        "enabled": notifications_enabled,
                        "profit_alerts": profit_alerts if notifications_enabled else False,
                        "loss_alerts": loss_alerts if notifications_enabled else False,
                        "system_alerts": True
                    },
                    "trading_mode": {
                        "paper_trading": paper_trading,
                        "paper_balance": paper_balance if paper_trading else None,
                        "paper_fees": 0.1 if paper_trading else None
                    },
                    "metadata": {
                        "created_at": datetime.datetime.now().isoformat(),
                        "version": "2.1",
                        "description": "GUI濡??ㅼ젙???ъ옄 ?꾨왂",
                        "last_modified": datetime.datetime.now().isoformat()
                    }
                }
                
                try:
                    with open(config_path, "w", encoding="utf-8") as f:
                        json.dump(gui_config, f, indent=2, ensure_ascii=False)
                    st.success("???ㅼ젙???깃났?곸쑝濡???λ릺?덉뒿?덈떎!")
                    st.balloons()
                    st.rerun()
                except Exception as e:
                    st.error(f"???ㅼ젙 ????ㅽ뙣: {str(e)}")
    
    with tab2:
        # JSON 吏곸젒 ?몄쭛
        st.markdown("### ?뱷 JSON 怨좉툒 ?몄쭛")
        st.info("?뮕 怨좉툒 ?ъ슜?먮? ?꾪븳 JSON 吏곸젒 ?몄쭛 紐⑤뱶?낅땲?? 臾몃쾿 ?ㅻ쪟??二쇱쓽?섏꽭??")
        
        edited_json = st.text_area(
            "JSON ?ㅼ젙 (怨좉툒 ?몄쭛)",
            value=json.dumps(config_data, indent=2, ensure_ascii=False),
            height=500,
            key="json_editor",
            help="JSON ?뺤떇?쇰줈 吏곸젒 ?몄쭛?????덉뒿?덈떎"
        )
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Save JSON", key="save_json", type="primary"):
                try:
                    parsed_data = json.loads(edited_json)
                    with open(config_path, "w", encoding="utf-8") as f:
                        json.dump(parsed_data, f, indent=2, ensure_ascii=False)
                    st.success("??JSON ?ㅼ젙????λ릺?덉뒿?덈떎!")
                    st.rerun()
                except json.JSONDecodeError as e:
                    st.error(f"??JSON ?뺤떇 ?ㅻ쪟: {str(e)}")
                except Exception as e:
                    st.error(f"??????ㅽ뙣: {str(e)}")
        
        with col2:
            if st.button("Validate JSON", key="validate_json"):
                try:
                    parsed_data = json.loads(edited_json)
                    required_fields = ['symbol', 'exchange', 'trading_type']
                    missing_fields = [field for field in required_fields if field not in parsed_data]
                    
                    if missing_fields:
                        st.warning(f"?좑툘 ?꾨씫???꾩닔 ?꾨뱶: {', '.join(missing_fields)}")
                    else:
                        st.success("???좏슚??寃???듦낵!")
                        
                except json.JSONDecodeError as e:
                    st.error(f"??JSON ?뺤떇 ?ㅻ쪟: {str(e)}")
        
        with col3:
            if st.button("?봽 ?먮낯 蹂듭썝", key="reset_json"):
                st.rerun()
    
    with tab3:
        # ?ㅼ젙 遺꾩꽍
        st.markdown("### ?뱤 ?ㅼ젙 遺꾩꽍 由ы룷??)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("##### ?뱢 嫄곕옒 ?뺣낫")
            st.metric("嫄곕옒 ?щ낵", config_data.get('symbol', 'N/A'))
            st.metric("嫄곕옒??, config_data.get('exchange', 'N/A'))
            st.metric("嫄곕옒 ???, config_data.get('trading_type', 'N/A'))
        
        with col2:
            st.markdown("##### ?뮥 ?먭툑 ?꾪솴")
            balance = config_data.get('balance', 0)
            leverage = config_data.get('leverage', 1)
            st.metric("?붽퀬", f"${balance:,.2f}" if balance else "N/A")
            st.metric("?덈쾭由ъ?", f"{leverage}x" if leverage else "N/A")
            
            if balance and leverage:
                effective_capital = balance * leverage
                st.metric("?좏슚 ?먮낯", f"${effective_capital:,.2f}")
        
        with col3:
            st.markdown("##### ?썳截?由ъ뒪??遺꾩꽍")
            if 'risk_management' in config_data:
                risk_config = config_data['risk_management']
                max_risk = risk_config.get('max_position_risk', 0)
                stop_loss = risk_config.get('stop_loss', 0)
                
                st.metric("理쒕? 由ъ뒪??, f"{max_risk}%" if max_risk else "N/A")
                st.metric("?먯젅留?, f"{stop_loss}%" if stop_loss else "N/A")
                
                if balance and max_risk:
                    risk_amount = balance * (max_risk / 100)
                    st.metric("由ъ뒪??湲덉븸", f"${risk_amount:,.2f}")
        
        # ?ㅼ젙 ?꾩꽦??泥댄겕
        st.markdown("---")
        st.markdown("### ???ㅼ젙 ?꾩꽦??泥댄겕")
        
        required_fields = ['symbol', 'exchange', 'trading_type', 'balance', 'leverage']
        optional_fields = ['strategy', 'risk_management', 'notifications']
        
        completion_score = 0
        total_fields = len(required_fields) + len(optional_fields)
        
        st.markdown("##### ?꾩닔 ?ㅼ젙")
        for field in required_fields:
            if field in config_data and config_data[field]:
                st.success(f"??{field}")
                completion_score += 1
            else:
                st.error(f"??{field} (?꾩닔)")
        
        st.markdown("##### ?좏깮 ?ㅼ젙")
        for field in optional_fields:
            if field in config_data and config_data[field]:
                st.success(f"??{field}")
                completion_score += 1
            else:
                st.warning(f"?좑툘 {field} (沅뚯옣)")
        
        completion_percentage = (completion_score / total_fields) * 100
        st.progress(completion_percentage / 100)
        st.write(f"**?꾩꽦?? {completion_percentage:.0f}%**")
        
    with tab4:
        # ?뚯뒪????
        st.markdown("### ?㎦ ?ㅼ젙 ?뚯뒪??)
        st.info("?ㅼ젙???꾨왂???щ컮瑜닿쾶 ?묐룞?섎뒗吏 ?뚯뒪?명빐蹂댁꽭??")
        
        if st.button("?봽 諛깊뀒?ㅽ듃 ?ㅽ뻾", key="run_backtest"):
            st.warning("?좑툘 諛깊뀒?ㅽ듃 湲곕뒫? 媛쒕컻 以묒엯?덈떎.")
        
        if st.button("?뱤 由ъ뒪???쒕??덉씠??, key="risk_simulation"):
            balance = config_data.get('balance', 10000)
            max_risk = config_data.get('risk_management', {}).get('max_position_risk', 2)
            
            st.markdown("##### ?쒕??덉씠??寃곌낵")
            worst_case_loss = balance * (max_risk / 100)
            st.metric("理쒕? ?덉긽 ?먯떎", f"${worst_case_loss:.2f}")
            
            remaining_balance = balance - worst_case_loss
            st.metric("?먯떎 ???붽퀬", f"${remaining_balance:.2f}")
            
            loss_percentage = (worst_case_loss / balance) * 100
            st.write(f"**?꾩껜 ?먭툑 ?鍮??먯떎瑜? {loss_percentage:.1f}%**")
        
        progress = 0
        total_fields = len(required_fields) + len(optional_fields)
        
        for field in required_fields:
            if field in config_data and config_data[field]:
                progress += 1
                st.success(f"??{field}: {config_data[field]}")
            else:
                st.error(f"??{field}: ?꾨씫??)
        
        for field in optional_fields:
            if field in config_data and config_data[field]:
                progress += 1
                st.success(f"??{field}: ?ㅼ젙??)
            else:
                st.warning(f"?좑툘 {field}: ?좏깮?ы빆")
        
        completion_rate = (progress / total_fields) * 100
        st.progress(completion_rate / 100)
        st.metric("?꾩꽦??, f"{completion_rate:.1f}%")

def display_config_list():
    """?ㅼ젙 ?뚯씪 紐⑸줉 ?쒖떆"""
    st.subheader("?뱛 ?ъ옄?ㅼ젙 ?뚯씪 紐⑸줉")
    
    configs_dir = Path("configs")
    if not configs_dir.exists():
        st.info("?뱚 configs ?대뜑媛 ?놁뒿?덈떎. 泥?踰덉㎏ ?ㅼ젙 ?뚯씪???앹꽦?섎㈃ ?먮룞?쇰줈 留뚮뱾?댁쭛?덈떎.")
        return
    
    # ?ъ옄?ㅼ젙怨?愿?⑥뾾???뚯씪?ㅼ쓣 ?쒖쇅?섎뒗 ?꾪꽣留?
    excluded_files = {
        'approved_coins_pumpdump.json',
        'approved_coins_top15mcap.json', 
        'approved_coins_top20mcap.json',
        'approved_coins_top23mcap.json',
        'favorite_symbols.json',
        'symbol_cache.json',
        'system_settings.json',
        'security_template.json'
    }
    
    # ?쒖쇅???⑦꽩??
    excluded_patterns = [
        'copy_*_approved_coins_*.json',  # 蹂듭궗??approved_coins ?뚯씪??
        'approved_coins_*.json',         # 紐⑤뱺 approved_coins ?뚯씪??
        '*_cache.json',                  # 罹먯떆 ?뚯씪??
        'symbol_*.json',                 # ?щ낵 愿???뚯씪??
    ]
    
    config_files = []
    all_json_files = list(configs_dir.glob("*.json"))
    
    for config_file in all_json_files:
        # ?쒖쇅 ?뚯씪 紐⑸줉???덈뒗吏 ?뺤씤
        if config_file.name in excluded_files:
            continue
            
        # ?쒖쇅 ?⑦꽩怨??쇱튂?섎뒗吏 ?뺤씤
        should_exclude = False
        for pattern in excluded_patterns:
            if config_file.match(pattern):
                should_exclude = True
                break
        
        if should_exclude:
            continue
            
        # ?뚯씪 ?댁슜???뺤씤?섏뿬 ?ъ옄?ㅼ젙 ?뚯씪?몄? 寃利?
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # ?ъ옄?ㅼ젙 ?뚯씪??媛?몄빞 ???꾩닔 ?ㅻ뱾 ?뺤씤
            required_keys = ['symbol', 'exchange']  # 理쒖냼?????ㅻ뱾???덉뼱????
            if not all(key in config_data for key in required_keys):
                continue  # ?ъ옄?ㅼ젙 ?뚯씪???꾨떂
                
            config_files.append(config_file)
            
        except (json.JSONDecodeError, Exception):
            continue  # JSON ?뚯떛 ?먮윭??湲고? ?먮윭媛 ?덈뒗 ?뚯씪? ?쒖쇅
    
    if not config_files:
        st.info("?뮕 ??λ맂 ?ъ옄?ㅼ젙 ?뚯씪???놁뒿?덈떎.")
        st.markdown("""
        ### ?렞 ?ъ옄?ㅼ젙 ?뚯씪 ?앹꽦?섍린
        
        **???ㅼ젙 ?앹꽦** 踰꾪듉???대┃?섏뿬 泥?踰덉㎏ ?ъ옄?ㅼ젙??留뚮뱾?대낫?몄슂!
        
        **?ы븿?섎뒗 ?뚯씪??**
        - 嫄곕옒 ?щ낵怨?嫄곕옒?뚭? ?뺤쓽???ㅼ젙 ?뚯씪
        - 諛깊뀒?ㅽ똿 留ㅺ컻蹂?섍? ?ы븿???ㅼ젙 ?뚯씪
        - ?ъ슜?먭? ?앹꽦??而ㅼ뒪? ?ъ옄?꾨왂 ?뚯씪
        
        **?쒖쇅?섎뒗 ?뚯씪??**
        - ?쒖뒪???ㅼ젙 ?뚯씪 (`system_settings.json`)
        - ?щ낵 罹먯떆 ?뚯씪 (`symbol_cache.json`, `favorite_symbols.json`)
        - ?뱀씤??肄붿씤 紐⑸줉 (`approved_coins_*.json`)
        - 蹂댁븞 ?쒗뵆由?(`security_template.json`)
        """)
        return
    
    # ?뚯씪 ?뺣낫瑜????뺥깭濡??쒖떆
    file_data = []
    for config_file in config_files:
        stat = config_file.stat()
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            symbol = config_data.get('symbol', 'N/A')
            exchange = config_data.get('exchange', 'N/A')
            trading_type = config_data.get('trading_type', 'N/A')
            
            # 異붽? ?뺣낫 ?쒖떆
            strategy_name = config_data.get('strategy_name', 'N/A')
            if strategy_name == 'N/A' and 'long' in config_data:
                strategy_name = 'DCA'  # DCA ?꾨왂 異붿젙
                
        except:
            symbol = exchange = trading_type = strategy_name = 'Error'
        
        file_data.append({
            '?뚯씪紐?: config_file.name,
            '?щ낵': symbol,
            '嫄곕옒??: exchange,
            '???: trading_type,
            '?꾨왂': strategy_name,
            '?ш린': f"{stat.st_size:,} bytes",
            '?섏젙??: datetime.datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
        })
    
    # ???쒖떆
    import pandas as pd
    df = pd.DataFrame(file_data)
    
    st.markdown(f"**?뱤 珥?{len(config_files)}媛쒖쓽 ?ъ옄?ㅼ젙 ?뚯씪**")
    
    # ?좏깮 媛?ν븳 ??
    selected_indices = st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        selection_mode="single-row",
        on_select="rerun"
    ).selection.rows
    
    if selected_indices:
        selected_file = config_files[selected_indices[0]]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("?뱰 ?몄쭛", key="edit_selected"):
                st.session_state['editing_file'] = str(selected_file)
                st.rerun()
        
        with col2:
            if st.button("?뱥 蹂듭궗", key="copy_selected"):
                new_name = f"copy_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{selected_file.name}"
                new_path = configs_dir / new_name
                
                try:
                    with open(selected_file, 'r', encoding='utf-8') as src:
                        with open(new_path, 'w', encoding='utf-8') as dst:
                            dst.write(src.read())
                    st.success(f"???ㅼ젙 ?뚯씪??{new_name}?쇰줈 蹂듭궗?섏뿀?듬땲??")
                    st.rerun()
                except Exception as e:
                    st.error(f"??蹂듭궗 ?ㅽ뙣: {str(e)}")
        
        with col3:
            if st.button("?뮶 諛깆뾽", key="backup_selected"):
                backup_dir = configs_dir / "backups"
                backup_dir.mkdir(exist_ok=True)
                
                backup_name = f"backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{selected_file.name}"
                backup_path = backup_dir / backup_name
                
                try:
                    with open(selected_file, 'r', encoding='utf-8') as src:
                        with open(backup_path, 'w', encoding='utf-8') as dst:
                            dst.write(src.read())
                    st.success(f"??諛깆뾽 ?꾨즺: {backup_name}")
                except Exception as e:
                    st.error(f"??諛깆뾽 ?ㅽ뙣: {str(e)}")
        
        with col4:
            if st.button("?뿊截???젣", key="delete_selected"):
                if st.session_state.get('confirm_delete'):
                    try:
                        selected_file.unlink()
                        st.success(f"??{selected_file.name}????젣?섏뿀?듬땲??")
                        if 'confirm_delete' in st.session_state:
                            del st.session_state['confirm_delete']
                        st.rerun()
                    except Exception as e:
                        st.error(f"????젣 ?ㅽ뙣: {str(e)}")
                else:
                    st.session_state['confirm_delete'] = True
                    st.warning("?좑툘 ?ㅼ떆 ??踰??대┃?섏뿬 ??젣瑜??뺤씤?섏꽭??")

def create_new_config():
    """???ㅼ젙 ?뚯씪 ?앹꽦"""
    st.subheader("?넅 ???ъ옄?ㅼ젙 ?앹꽦")
    
    # ?쒗뵆由??좏깮
    template_options = {
        "湲곕낯 DCA ?꾨왂": {
            "symbol": "BTCUSDT",
            "exchange": "binance",
            "trading_type": "futures",
            "balance": 10000,
            "leverage": 1,
            "strategy": {
                "type": "dca",
                "grid_spacing": 0.01,
                "position_size": 0.1,
                "entry_rules": {
                    "price_deviation": 0.02,
                    "volume_threshold": 1000
                },
                "exit_rules": {
                    "profit_target": 0.03,
                    "max_holding_time": "24h"
                }
            },
            "risk_management": {
                "max_position_risk": 2.0,
                "stop_loss": 5.0,
                "max_drawdown": 10.0,
                "position_sizing": "fixed"
            },
            "trading_hours": {
                "enabled": False,
                "start_time": "09:00",
                "end_time": "17:00",
                "timezone": "UTC"
            },
            "notifications": {
                "enabled": True,
                "profit_alerts": True,
                "loss_alerts": True,
                "system_alerts": True
            },
            "trading_mode": {
                "paper_trading": True,
                "paper_balance": 100000.0,
                "paper_fees": 0.1
            }
        },
        "洹몃━???몃젅?대뵫": {
            "symbol": "ETHUSDT",
            "exchange": "binance",
            "trading_type": "futures",
            "balance": 5000,
            "leverage": 2,
            "strategy": {
                "type": "grid",
                "grid_spacing": 0.005,
                "position_size": 0.05,
                "grid_levels": 10,
                "entry_rules": {
                    "price_deviation": 0.01,
                    "volume_threshold": 500
                },
                "exit_rules": {
                    "profit_target": 0.02,
                    "max_holding_time": "12h"
                }
            },
            "risk_management": {
                "max_position_risk": 1.5,
                "stop_loss": 3.0,
                "max_drawdown": 8.0,
                "position_sizing": "percentage"
            },
            "trading_hours": {
                "enabled": True,
                "start_time": "08:00",
                "end_time": "20:00",
                "timezone": "UTC"
            },
            "notifications": {
                "enabled": True,
                "profit_alerts": True,
                "loss_alerts": True,
                "system_alerts": False
            },
            "trading_mode": {
                "paper_trading": False,
                "paper_balance": 50000.0,
                "paper_fees": 0.075
            }
        },
        "怨좎쐞???ㅼ틮??: {
            "symbol": "SOLUSDT",
            "exchange": "bybit",
            "trading_type": "futures",
            "balance": 20000,
            "leverage": 5,
            "strategy": {
                "type": "scalping",
                "grid_spacing": 0.002,
                "position_size": 0.2,
                "entry_rules": {
                    "price_deviation": 0.005,
                    "volume_threshold": 2000
                },
                "exit_rules": {
                    "profit_target": 0.015,
                    "max_holding_time": "4h"
                }
            },
            "risk_management": {
                "max_position_risk": 5.0,
                "stop_loss": 2.0,
                "max_drawdown": 15.0,
                "position_sizing": "kelly"
            },
            "trading_hours": {
                "enabled": False,
                "start_time": "00:00",
                "end_time": "23:59",
                "timezone": "UTC"
            },
            "notifications": {
                "enabled": True,
                "profit_alerts": True,
                "loss_alerts": True,
                "system_alerts": True
            },
            "trading_mode": {
                "paper_trading": False,
                "paper_balance": 200000.0,
                "paper_fees": 0.05
            }
        }
    }
    
    selected_template = st.selectbox("?쒗뵆由??좏깮", list(template_options.keys()))
    
    col1, col2 = st.columns(2)
    
    with col1:
        config_name = st.text_input("?ㅼ젙 ?뚯씪 ?대쫫", value=f"investment_config_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    
    with col2:
        if st.button("?렞 ?쒗뵆由??꾨━酉?, key="preview_template"):
            st.json(template_options[selected_template])
    
    if st.button("?????ㅼ젙 ?앹꽦", key="create_config"):
        configs_dir = Path("configs")
        configs_dir.mkdir(exist_ok=True)
        
        config_path = configs_dir / config_name
        
        if config_path.exists():
            st.error(f"???뚯씪???대? 議댁옱?⑸땲?? {config_name}")
        else:
            try:
                config_data = template_options[selected_template].copy()
                config_data.update({
                    "created_at": datetime.datetime.now().isoformat(),
                    "version": "1.0",
                    "template": selected_template
                })
                
                with open(config_path, 'w', encoding='utf-8') as f:
                    json.dump(config_data, f, indent=2, ensure_ascii=False)
                
                st.success(f"?????ъ옄?ㅼ젙???앹꽦?섏뿀?듬땲?? {config_name}")
                st.session_state['editing_file'] = str(config_path)
                st.rerun()
                
            except Exception as e:
                st.error(f"???앹꽦 ?ㅽ뙣: {str(e)}")

def load_existing_config():
    """湲곗〈 ?ㅼ젙 ?뚯씪 遺덈윭?ㅺ린 - 媛쒖꽑??UI"""
    st.subheader("?뱚 湲곗〈 ?ъ옄?ㅼ젙 遺덈윭?ㅺ린")
    
    configs_dir = Path("configs")
    if not configs_dir.exists():
        st.warning("?뱚 configs ?대뜑媛 ?놁뒿?덈떎.")
        return
    
    config_files = list(configs_dir.glob("*.json"))
    
    if not config_files:
        st.info("?뱞 ?ㅼ젙 ?뚯씪???놁뒿?덈떎. ???ㅼ젙???앹꽦?대낫?몄슂.")
        return
    
    # ?뚯씪 ?뺣낫瑜??섏쭛?섍퀬 ?뺣젹
    file_info = []
    for file_path in config_files:
        try:
            stat = file_path.stat()
            modified_time = datetime.datetime.fromtimestamp(stat.st_mtime)
            
            # ?뚯씪 ?댁슜?먯꽌 異붽? ?뺣낫 ?쎄린
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    template = data.get('template', '?????놁쓬')
                    symbol = data.get('symbol', '誘몄꽕??)
                    strategy_type = data.get('strategy', {}).get('type', '誘몄꽕??)
            except:
                template = "?ㅻ쪟"
                symbol = "誘몄꽕??
                strategy_type = "誘몄꽕??
            
            file_info.append({
                'path': file_path,
                'name': file_path.name,
                'modified': modified_time,
                'template': template,
                'symbol': symbol,
                'strategy': strategy_type
            })
        except:
            continue
    
    # 理쒓렐 ?섏젙 ?쒖쑝濡??뺣젹
    file_info.sort(key=lambda x: x['modified'], reverse=True)
    
    st.markdown(f"**珥?{len(file_info)}媛쒖쓽 ?ㅼ젙 ?뚯씪**")
    
    # 寃??諛??꾪꽣留?
    col1, col2 = st.columns([2, 1])
    with col1:
        search_query = st.text_input("?뵇 ?뚯씪紐??먮뒗 ?щ낵 寃??, placeholder="?? BTC, myconfig...")
    with col2:
        sort_by = st.selectbox("?뺣젹", ["理쒓렐 ?섏젙", "?뚯씪紐?, "?쒗뵆由?])
    
    # 寃???꾪꽣留?
    if search_query:
        file_info = [f for f in file_info if 
                    search_query.lower() in f['name'].lower() or 
                    search_query.lower() in f['symbol'].lower()]
    
    # ?뺣젹 ?곸슜
    if sort_by == "?뚯씪紐?:
        file_info.sort(key=lambda x: x['name'])
    elif sort_by == "?쒗뵆由?:
        file_info.sort(key=lambda x: x['template'])
    
    # 移대뱶 ?뺥깭濡??뚯씪 紐⑸줉 ?쒖떆
    for i, file_data in enumerate(file_info):
        with st.container():
            # 移대뱶 ?ㅽ???
            template_color = {
                "湲곕낯 DCA ?꾨왂": "#4CAF50",
                "洹몃━???몃젅?대뵫": "#2196F3", 
                "怨좎쐞???ㅼ틮??: "#FF9800"
            }.get(file_data['template'], "#9E9E9E")
            
            st.markdown(f"""
            <div style="
                border: 2px solid {template_color};
                border-radius: 12px;
                padding: 15px;
                margin: 8px 0;
                background: linear-gradient(135deg, {template_color}15, {template_color}08);
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            ">
                <div style="display: flex; justify-content: space-between; align-items: start;">
                    <div>
                        <h4 style="margin: 0; color: {template_color}; font-weight: bold;">
                            ?뱞 {file_data['name']}
                        </h4>
                        <p style="margin: 5px 0; color: #333; font-size: 14px;">
                            <strong>?뮦 ?щ낵:</strong> {file_data['symbol']} ??
                            <strong>?뱤 ?꾨왂:</strong> {file_data['strategy']}
                        </p>
                        <p style="margin: 5px 0; color: #666; font-size: 12px;">
                            <strong>?뱷 ?쒗뵆由?</strong> {file_data['template']} ??
                            <strong>?븩 ?섏젙:</strong> {file_data['modified'].strftime('%Y-%m-%d %H:%M')}
                        </p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # ?≪뀡 踰꾪듉??
            col_load, col_preview, col_duplicate, col_delete = st.columns([2, 2, 2, 1])
            
            with col_load:
                if st.button(
                    f"?뱿 遺덈윭?ㅺ린",
                    key=f"load_{i}",
                    use_container_width=True,
                    type="primary"
                ):
                    st.session_state['editing_file'] = str(file_data['path'])
                    st.rerun()
            
            with col_preview:
                if st.button(f"?몓截?誘몃━蹂닿린", key=f"preview_{i}", use_container_width=True):
                    try:
                        with open(file_data['path'], 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        
                        with st.expander(f"?뱥 {file_data['name']} 誘몃━蹂닿린", expanded=True):
                            st.json(data)
                    except Exception as e:
                        st.error(f"誘몃━蹂닿린 ?ㅽ뙣: {str(e)}")
            
            with col_duplicate:
                if st.button(f"?뱞 蹂듭궗", key=f"duplicate_{i}", use_container_width=True):
                    try:
                        # ???대쫫 ?앹꽦
                        base_name = file_data['path'].stem
                        new_name = f"{base_name}_copy_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                        new_path = file_data['path'].parent / new_name
                        
                        # ?뚯씪 蹂듭궗
                        with open(file_data['path'], 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        
                        data['created_at'] = datetime.datetime.now().isoformat()
                        data['original_file'] = file_data['name']
                        
                        with open(new_path, 'w', encoding='utf-8') as f:
                            json.dump(data, f, indent=2, ensure_ascii=False)
                        
                        st.success(f"??蹂듭궗?? {new_name}")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"蹂듭궗 ?ㅽ뙣: {str(e)}")
            
            with col_delete:
                if st.button("?뿊截?, key=f"delete_{i}", help="??젣"):
                    # ??젣 ?뺤씤
                    if f"confirm_delete_{i}" not in st.session_state:
                        st.session_state[f"confirm_delete_{i}"] = False
                    
                    if st.session_state[f"confirm_delete_{i}"]:
                        try:
                            file_data['path'].unlink()
                            st.success(f"????젣?? {file_data['name']}")
                            st.rerun()
                        except Exception as e:
                            st.error(f"??젣 ?ㅽ뙣: {str(e)}")
                    else:
                        st.session_state[f"confirm_delete_{i}"] = True
                        st.warning("?ㅼ떆 ?대┃?섏뿬 ??젣 ?뺤씤")
            
            st.markdown("---")
    
    if not file_info:
        st.info("?뵇 寃??寃곌낵媛 ?놁뒿?덈떎.")

# 硫붿씤 濡쒖쭅
if 'editing_file' in st.session_state and os.path.exists(st.session_state['editing_file']):
    # ?뚯씪 ?몄쭛 紐⑤뱶
    config_path = st.session_state['editing_file']
    
    # ?ㅻ줈媛湲?踰꾪듉?????덉뿉 ?꾧쾶
    col1, col2, col3 = st.columns([2, 6, 2])
    with col1:
        if st.button("???ㅻ줈媛湲?, key="back_to_list", use_container_width=True, type="secondary"):
            del st.session_state['editing_file']
            st.rerun()
    
    with col2:
        st.markdown(f"### ?뱷 ?몄쭛 以? **{Path(config_path).name}**")
    
    with col3:
        # ?뚯씪 ?뺣낫 ?붿빟
        try:
            stat = Path(config_path).stat()
            file_size = stat.st_size
            st.metric("?뚯씪 ?ш린", f"{file_size:,} bytes")
        except:
            pass
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        
        display_config_editor(config_path, config_data)
        
    except Exception as e:
        st.error(f"???뚯씪 ?쎄린 ?ㅽ뙣: {str(e)}")
        del st.session_state['editing_file']

else:
    # ?≪뀡???곕Ⅸ ?붾㈃ ?쒖떆
    action = st.session_state.get('action', 'dashboard')
    
    if action == 'dashboard':
        # ?덈줈????쒕낫??酉?
        st.markdown("## ?뱤 ?ъ옄?ㅼ젙 ??쒕낫??)
        
        # 鍮좊Ⅸ ?듦퀎
        configs_dir = Path("configs")
        if configs_dir.exists():
            config_files = []
            excluded_files = {
                'approved_coins_pumpdump.json', 'approved_coins_top15mcap.json', 
                'approved_coins_top20mcap.json', 'approved_coins_top23mcap.json',
                'favorite_symbols.json', 'symbol_cache.json', 'system_settings.json',
                'security_template.json'
            }
            
            for config_file in configs_dir.glob("*.json"):
                if config_file.name in excluded_files:
                    continue
                try:
                    with open(config_file, 'r', encoding='utf-8') as f:
                        config_data = json.load(f)
                    if 'symbol' in config_data and 'exchange' in config_data:
                        config_files.append(config_file)
                except:
                    continue
            
            # ??쒕낫???듦퀎 移대뱶
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown("""
                <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1rem; border-radius: 10px; color: white;'>
                    <h3 style='margin: 0; font-size: 2rem;'>{}</h3>
                    <p style='margin: 0; opacity: 0.8;'>珥??ㅼ젙 ?뚯씪</p>
                </div>
                """.format(len(config_files)), unsafe_allow_html=True)
            
            with col2:
                paper_trading_count = 0
                for config_file in config_files:
                    try:
                        with open(config_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        if data.get('trading_mode', {}).get('paper_trading'):
                            paper_trading_count += 1
                    except:
                        continue
                
                st.markdown("""
                <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 1rem; border-radius: 10px; color: white;'>
                    <h3 style='margin: 0; font-size: 2rem;'>{}</h3>
                    <p style='margin: 0; opacity: 0.8;'>紐⑥쓽?ъ옄 ?ㅼ젙</p>
                </div>
                """.format(paper_trading_count), unsafe_allow_html=True)
            
            with col3:
                real_trading_count = len(config_files) - paper_trading_count
                st.markdown("""
                <div style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); padding: 1rem; border-radius: 10px; color: white;'>
                    <h3 style='margin: 0; font-size: 2rem;'>{}</h3>
                    <p style='margin: 0; opacity: 0.8;'>?ㅺ굅???ㅼ젙</p>
                </div>
                """.format(real_trading_count), unsafe_allow_html=True)
            
            with col4:
                exchanges = set()
                for config_file in config_files:
                    try:
                        with open(config_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        exchanges.add(data.get('exchange', 'unknown'))
                    except:
                        continue
                
                st.markdown("""
                <div style='background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); padding: 1rem; border-radius: 10px; color: white;'>
                    <h3 style='margin: 0; font-size: 2rem;'>{}</h3>
                    <p style='margin: 0; opacity: 0.8;'>?곌껐??嫄곕옒??/p>
                </div>
                """.format(len(exchanges)), unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # 理쒓렐 ?뚯씪??
            if config_files:
                st.markdown("### ?뱛 理쒓렐 ?ㅼ젙 ?뚯씪")
                recent_files = sorted(config_files, key=lambda x: x.stat().st_mtime, reverse=True)[:5]
                
                for i, config_file in enumerate(recent_files):
                    with st.expander(f"?뱞 {config_file.name}", expanded=(i == 0)):
                        try:
                            with open(config_file, 'r', encoding='utf-8') as f:
                                data = json.load(f)
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.write(f"**?щ낵:** {data.get('symbol', 'N/A')}")
                                st.write(f"**嫄곕옒??** {data.get('exchange', 'N/A')}")
                            with col2:
                                st.write(f"**嫄곕옒 ???** {data.get('trading_type', 'N/A')}")
                                strategy = data.get('strategy', {})
                                st.write(f"**?꾨왂:** {strategy.get('type', 'N/A')}")
                            with col3:
                                if st.button("?몄쭛", key=f"edit_recent_{i}"):
                                    st.session_state['editing_file'] = str(config_file)
                                    st.rerun()
                        
                        except Exception as e:
                            st.error(f"?뚯씪 ?쎄린 ?ㅻ쪟: {str(e)}")
            
            # 鍮좊Ⅸ ?≪뀡 踰꾪듉??
            st.markdown("### ?? 鍮좊Ⅸ ?쒖옉")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("?넅 ???ㅼ젙 留뚮뱾湲?, use_container_width=True, type="primary"):
                    st.session_state['action'] = 'create_new'
                    st.rerun()
            
            with col2:
                if st.button("占?湲곗〈 ?ㅼ젙 ?몄쭛", use_container_width=True):
                    st.session_state['action'] = 'load_existing'
                    st.rerun()
            
            with col3:
                if st.button("?렓 ?쒗뵆由??ъ슜", use_container_width=True):
                    st.session_state['action'] = 'templates'
                    st.rerun()
        
        else:
            st.warning("?좑툘 configs ?대뜑媛 議댁옱?섏? ?딆뒿?덈떎.")
            if st.button("?뱚 configs ?대뜑 ?앹꽦"):
                configs_dir.mkdir(exist_ok=True)
                st.success("??configs ?대뜑瑜??앹꽦?덉뒿?덈떎!")
                st.rerun()
    
    elif action == 'create_new':
        create_new_config()
    elif action == 'load_existing':
        load_existing_config()
    elif action == 'templates':
        st.markdown("## ?렓 ?꾨왂 ?쒗뵆由?媛ㅻ윭由?)
        st.markdown("寃利앸맂 ?ъ옄 ?꾨왂 ?쒗뵆由우쓣 ?ъ슜?섏뿬 鍮좊Ⅴ寃??ㅼ젙???쒖옉?섏꽭??")
        
        # ?쒗뵆由?移대뱶??
        templates = [
            {
                "name": "?렞 蹂댁닔??DCA",
                "description": "?덉젙?곸씤 ?щ윭 鍮꾩슜 ?됯퇏???꾨왂",
                "risk": "??쓬",
                "return": "以묎컙"
            },
            {
                "name": "???곴레??洹몃━??,
                "description": "?믪? ?섏씡???꾪븳 洹몃━???몃젅?대뵫",
                "risk": "?믪쓬", 
                "return": "?믪쓬"
            },
            {
                "name": "?썳截??덉쟾 ?곗꽑",
                "description": "由ъ뒪??理쒖냼?붿뿉 以묒젏?????꾨왂",
                "risk": "留ㅼ슦 ??쓬",
                "return": "??쓬"
            }
        ]
        
        cols = st.columns(len(templates))
        for i, template in enumerate(templates):
            with cols[i]:
                st.markdown(f"""
                <div style='border: 1px solid #e2e8f0; border-radius: 10px; padding: 1rem; height: 200px;'>
                    <h4 style='margin: 0 0 0.5rem 0;'>{template['name']}</h4>
                    <p style='color: #64748b; font-size: 0.9rem;'>{template['description']}</p>
                    <div style='margin-top: 1rem;'>
                        <small><strong>由ъ뒪??</strong> {template['risk']}</small><br>
                        <small><strong>?덉긽 ?섏씡:</strong> {template['return']}</small>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"?ъ슜?섍린", key=f"template_{i}", use_container_width=True):
                    st.session_state['selected_template'] = template['name']
                    st.session_state['action'] = 'create_new'
                    st.rerun()
        
    elif action == 'backup_management':
        st.markdown("## ?뮶 諛깆뾽 愿由ъ꽱??)
        backup_dir = Path("configs/backups")
        if backup_dir.exists():
            backup_files = list(backup_dir.glob("*.json"))
            if backup_files:
                st.success(f"?뱚 珥?{len(backup_files)}媛쒖쓽 諛깆뾽 ?뚯씪???덉뒿?덈떎.")
                
                # 諛깆뾽 ?뚯씪 紐⑸줉???뚯씠釉붾줈 ?쒖떆
                backup_data = []
                for backup_file in backup_files:
                    stat = backup_file.stat()
                    backup_data.append({
                        '?뚯씪紐?: backup_file.name,
                        '?ш린': f"{stat.st_size:,} bytes",
                        '?앹꽦??: datetime.datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
                    })
                
                import pandas as pd
                df = pd.DataFrame(backup_data)
                st.dataframe(df, use_container_width=True)
                
                if st.button("占쏙툘 紐⑤뱺 諛깆뾽 ?뚯씪 ?뺣━"):
                    for backup_file in backup_files:
                        backup_file.unlink()
                    st.success("??紐⑤뱺 諛깆뾽 ?뚯씪????젣?섏뿀?듬땲??")
                    st.rerun()
            else:
                st.info("?뱛 諛깆뾽 ?뚯씪???놁뒿?덈떎.")
        else:
            st.info("?뱛 諛깆뾽 ?대뜑媛 ?놁뒿?덈떎.")
            if st.button("?뱚 諛깆뾽 ?대뜑 ?앹꽦"):
                backup_dir.mkdir(parents=True, exist_ok=True)
                st.success("??諛깆뾽 ?대뜑瑜??앹꽦?덉뒿?덈떎!")
                st.rerun()
    else:
        # 湲곕낯: ?뚯씪 紐⑸줉 ?쒖떆 (?덇굅??吏??
        display_config_list()

# ?명꽣
st.markdown("---")
st.markdown("""
<div style='background: #f8fafc; padding: 2rem; border-radius: 10px; text-align: center; margin-top: 2rem;'>
    <h4 style='margin: 0; color: #1e293b;'>?뮳 ?ъ옄?ㅼ젙 愿由ъ꽱??/h4>
    <p style='margin: 0.5rem 0 0 0; color: #64748b;'>PassivBot AI Trading Configuration Manager v2.1</p>
    <p style='margin: 0.5rem 0 0 0; color: #94a3b8; font-size: 0.9rem;'>?덉쟾?섍퀬 ?⑥쑉?곸씤 AI ?몃젅?대뵫???꾪븳 ?듯빀 愿由??붾（??/p>
</div>
""", unsafe_allow_html=True)


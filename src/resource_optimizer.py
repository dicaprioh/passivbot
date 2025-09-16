#!/usr/bin/env python3
"""
由ъ냼??理쒖쟻??諛??깅뒫 媛쒖꽑 紐⑤뱢
Resource Optimization and Performance Enhancement Module
"""

import gc
import os
import sys
import psutil
import tracemalloc
import time
import logging
import json
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
import threading
import weakref
from functools import wraps, lru_cache
from contextlib import contextmanager
import pandas as pd
import numpy as np

# 濡쒓퉭 ?ㅼ젙
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ResourceOptimizer:
    """?쒖뒪??由ъ냼??理쒖쟻??留ㅻ땲?"""
    
    def __init__(self):
        self.process = psutil.Process()
        self.memory_cache = {}
        self.optimization_history = []
        self.gc_threshold_original = gc.get_threshold()
        self.pandas_optimized = False
        
    def optimize_memory_settings(self):
        """硫붾え由??ㅼ젙 理쒖쟻??""
        try:
            # 媛鍮꾩? 而щ젆???꾧퀎媛?議곗젙
            gc.set_threshold(700, 10, 10)  # ??鍮덈쾲??GC
            
            # Pandas 硫붾え由?理쒖쟻??
            if not self.pandas_optimized:
                pd.set_option('mode.copy_on_write', True)
                pd.set_option('compute.use_bottleneck', True)
                pd.set_option('compute.use_numexpr', True)
                self.pandas_optimized = True
            
            # NumPy ?ㅼ젙 理쒖쟻??
            os.environ['OPENBLAS_NUM_THREADS'] = '1'
            os.environ['MKL_NUM_THREADS'] = '1'
            os.environ['NUMEXPR_MAX_THREADS'] = '1'
            
            logger.info("硫붾え由??ㅼ젙 理쒖쟻???꾨즺")
            
        except Exception as e:
            logger.error(f"硫붾え由??ㅼ젙 理쒖쟻???ㅽ뙣: {e}")
    
    def optimize_pandas_dataframes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Pandas DataFrame 硫붾え由?理쒖쟻??""
        try:
            memory_before = df.memory_usage(deep=True).sum()
            
            # ?곗씠?????理쒖쟻??
            for col in df.columns:
                col_type = df[col].dtype
                
                if col_type == 'object':
                    # 臾몄옄?댁쓣 移댄뀒怨좊━濡?蹂??(諛섎났?섎뒗 媛믪씠 留롮쓣 ??
                    num_unique_values = len(df[col].unique())
                    num_total_values = len(df[col])
                    if num_unique_values / num_total_values < 0.5:
                        df[col] = df[col].astype('category')
                
                elif col_type == 'float64':
                    # float64瑜?float32濡??ㅼ슫罹먯뒪??
                    if df[col].min() > np.finfo(np.float32).min and df[col].max() < np.finfo(np.float32).max:
                        df[col] = pd.to_numeric(df[col], downcast='float')
                
                elif col_type == 'int64':
                    # int64瑜????묒? ?뺤닔?뺤쑝濡??ㅼ슫罹먯뒪??
                    df[col] = pd.to_numeric(df[col], downcast='integer')
            
            memory_after = df.memory_usage(deep=True).sum()
            reduction = (memory_before - memory_after) / memory_before * 100
            
            logger.info(f"DataFrame 硫붾え由?理쒖쟻?? {reduction:.1f}% ?덉빟 ({memory_before/1024/1024:.1f}MB -> {memory_after/1024/1024:.1f}MB)")
            
            return df
            
        except Exception as e:
            logger.error(f"DataFrame 理쒖쟻???ㅽ뙣: {e}")
            return df
    
    def memory_efficient_chunking(self, data: List, chunk_size: int = 1000):
        """硫붾え由??⑥쑉?곸씤 泥?궧 泥섎━"""
        for i in range(0, len(data), chunk_size):
            yield data[i:i + chunk_size]
    
    @contextmanager
    def memory_monitor(self, operation_name: str):
        """硫붾え由??ъ슜??紐⑤땲?곕쭅 而⑦뀓?ㅽ듃"""
        memory_before = self.process.memory_info().rss / 1024 / 1024
        start_time = time.time()
        
        try:
            yield
        finally:
            memory_after = self.process.memory_info().rss / 1024 / 1024
            elapsed_time = time.time() - start_time
            memory_diff = memory_after - memory_before
            
            logger.info(f"{operation_name}: {elapsed_time:.2f}s, 硫붾え由?蹂?? {memory_diff:+.1f}MB")
    
    def force_garbage_collection(self):
        """媛뺤젣 媛鍮꾩? 而щ젆??""
        collected = gc.collect()
        logger.info(f"媛鍮꾩? 而щ젆???꾨즺: {collected}媛?媛앹껜 ?뺣━")
        return collected
    
    def get_memory_usage(self) -> Dict[str, float]:
        """?꾩옱 硫붾え由??ъ슜??諛섑솚"""
        memory_info = self.process.memory_info()
        return {
            'rss_mb': memory_info.rss / 1024 / 1024,
            'vms_mb': memory_info.vms / 1024 / 1024,
            'percent': self.process.memory_percent(),
            'available_mb': psutil.virtual_memory().available / 1024 / 1024
        }
    
    def optimize_imports(self):
        """?숈쟻 ?꾪룷??理쒖쟻??""
        # ?꾩슂???뚮쭔 臾닿굅???쇱씠釉뚮윭由??꾪룷??
        def lazy_import(module_name):
            def _import():
                return __import__(module_name)
            return _import
        
        return {
            'matplotlib': lazy_import('matplotlib.pyplot'),
            'seaborn': lazy_import('seaborn'),
            'plotly': lazy_import('plotly.graph_objects'),
        }

class CacheManager:
    """?⑥쑉?곸씤 罹먯떆 愿由?""
    
    def __init__(self, max_size: int = 128):
        self.cache = {}
        self.max_size = max_size
        self.access_times = {}
        
    @lru_cache(maxsize=256)
    def cached_calculation(self, *args, **kwargs):
        """LRU 罹먯떆瑜??ъ슜??怨꾩궛 寃곌낵 罹먯떛"""
        pass
    
    def clear_old_cache(self, max_age_hours: int = 24):
        """?ㅻ옒??罹먯떆 ?뺣━"""
        current_time = time.time()
        keys_to_remove = []
        
        for key, access_time in self.access_times.items():
            if current_time - access_time > max_age_hours * 3600:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            self.cache.pop(key, None)
            self.access_times.pop(key, None)
        
        logger.info(f"罹먯떆 ?뺣━ ?꾨즺: {len(keys_to_remove)}媛???ぉ ?쒓굅")

class IOOptimizer:
    """I/O ?묒뾽 理쒖쟻??""
    
    @staticmethod
    def read_json_efficiently(file_path: str) -> Dict[str, Any]:
        """硫붾え由??⑥쑉?곸씤 JSON ?쎄린"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"JSON ?쎄린 ?ㅽ뙣 {file_path}: {e}")
            return {}
    
    @staticmethod
    def write_json_efficiently(data: Dict[str, Any], file_path: str):
        """硫붾え由??⑥쑉?곸씤 JSON ?곌린"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"JSON ?곌린 ?ㅽ뙣 {file_path}: {e}")
    
    @staticmethod
    def read_csv_chunked(file_path: str, chunk_size: int = 10000):
        """泥?겕 ?⑥쐞濡?CSV ?쎄린"""
        try:
            for chunk in pd.read_csv(file_path, chunksize=chunk_size):
                yield chunk
        except Exception as e:
            logger.error(f"CSV ?쎄린 ?ㅽ뙣 {file_path}: {e}")

def memory_profiler(func):
    """硫붾え由??ъ슜???꾨줈?뚯씪留??곗퐫?덉씠??""
    @wraps(func)
    def wrapper(*args, **kwargs):
        tracemalloc.start()
        start_memory = psutil.Process().memory_info().rss
        
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            current, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            end_memory = psutil.Process().memory_info().rss
            
            logger.info(f"{func.__name__}: 硫붾え由??ъ슜??{(end_memory - start_memory)/1024/1024:.1f}MB, ?쇳겕: {peak/1024/1024:.1f}MB")
    
    return wrapper

class PerformanceOptimizer:
    """?깅뒫 理쒖쟻??留ㅻ땲?"""
    
    def __init__(self):
        self.resource_optimizer = ResourceOptimizer()
        self.cache_manager = CacheManager()
        self.io_optimizer = IOOptimizer()
        
    def optimize_system(self):
        """?쒖뒪???꾩껜 理쒖쟻??""
        logger.info("?쒖뒪??理쒖쟻???쒖옉...")
        
        # 硫붾え由??ㅼ젙 理쒖쟻??
        self.resource_optimizer.optimize_memory_settings()
        
        # 媛鍮꾩? 而щ젆??
        self.resource_optimizer.force_garbage_collection()
        
        # 罹먯떆 ?뺣━
        self.cache_manager.clear_old_cache()
        
        logger.info("?쒖뒪??理쒖쟻???꾨즺")
    
    def get_optimization_report(self) -> Dict[str, Any]:
        """理쒖쟻??蹂닿퀬???앹꽦"""
        memory_info = self.resource_optimizer.get_memory_usage()
        
        return {
            'timestamp': datetime.now().isoformat(),
            'memory_usage': memory_info,
            'gc_stats': gc.get_stats(),
            'cache_size': len(self.cache_manager.cache),
            'recommendations': self._generate_recommendations(memory_info)
        }
    
    def _generate_recommendations(self, memory_info: Dict[str, float]) -> List[str]:
        """?깅뒫 媛쒖꽑 沅뚯옣?ы빆 ?앹꽦"""
        recommendations = []
        
        if memory_info['percent'] > 80:
            recommendations.append("硫붾え由??ъ슜?됱씠 ?믪뒿?덈떎. 媛鍮꾩? 而щ젆?섏쓣 ?ㅽ뻾?섍굅??罹먯떆瑜??뺣━?섏꽭??")
        
        if memory_info['available_mb'] < 1000:
            recommendations.append("?ъ슜 媛?ν븳 硫붾え由ш? 遺議깊빀?덈떎. 遺덊븘?뷀븳 ?꾨줈?몄뒪瑜?醫낅즺?섏꽭??")
        
        if len(self.cache_manager.cache) > 1000:
            recommendations.append("罹먯떆 ?ш린媛 ?쎈땲?? ?ㅻ옒??罹먯떆瑜??뺣━?섏꽭??")
        
        return recommendations

# ?꾩뿭 理쒖쟻???몄뒪?댁뒪
global_optimizer = PerformanceOptimizer()

def optimize_passivbot():
    """PassivBot ?꾩슜 理쒖쟻??""
    logger.info("PassivBot 理쒖쟻???쒖옉...")
    
    try:
        # ?쒖뒪??理쒖쟻??
        global_optimizer.optimize_system()
        
        # ?밸퀎??PassivBot 理쒖쟻??
        # 1. Pandas ?ㅼ젙 理쒖쟻??
        pd.set_option('display.max_rows', 100)
        pd.set_option('display.max_columns', 20)
        
        # 2. NumPy ?ㅼ젙 理쒖쟻??
        np.seterr(all='ignore')  # 寃쎄퀬 ?듭젣
        
        # 3. ?뚮’??理쒖쟻??
        import matplotlib
        matplotlib.use('Agg')  # GUI ?녿뒗 諛깆뿏???ъ슜
        
        logger.info("PassivBot 理쒖쟻???꾨즺")
        
    except Exception as e:
        logger.error(f"PassivBot 理쒖쟻???ㅽ뙣: {e}")

if __name__ == "__main__":
    # 理쒖쟻???ㅽ뻾
    optimize_passivbot()
    
    # 蹂닿퀬???앹꽦
    report = global_optimizer.get_optimization_report()
    print(json.dumps(report, indent=2, ensure_ascii=False))

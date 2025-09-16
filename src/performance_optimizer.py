#!/usr/bin/env python3
"""
?깅뒫 理쒖쟻???꾨왂 援ы쁽 紐⑤뱢
Performance Optimization Strategy Implementation
"""

import asyncio
import time
import threading
import multiprocessing
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from functools import lru_cache, wraps
from typing import Dict, List, Any, Callable, Optional, Tuple
import numpy as np
import pandas as pd
import logging
import gc
import weakref
from dataclasses import dataclass
from collections import defaultdict, deque
import pickle
import json
import os
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class PerformanceMetrics:
    """?깅뒫 硫뷀듃由??곗씠???대옒??""
    operation: str
    start_time: float
    end_time: float
    memory_before: float
    memory_after: float
    cpu_percent: float
    success: bool
    error_message: Optional[str] = None
    
    @property
    def duration(self) -> float:
        return self.end_time - self.start_time
    
    @property
    def memory_delta(self) -> float:
        return self.memory_after - self.memory_before

class PerformanceTracker:
    """?깅뒫 異붿쟻 諛?遺꾩꽍"""
    
    def __init__(self):
        self.metrics: List[PerformanceMetrics] = []
        self.operation_stats = defaultdict(list)
        
    def track_operation(self, operation_name: str):
        """?묒뾽 ?깅뒫 異붿쟻 ?곗퐫?덉씠??""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                import psutil
                process = psutil.Process()
                
                start_time = time.time()
                memory_before = process.memory_info().rss / 1024 / 1024
                cpu_before = process.cpu_percent()
                
                try:
                    result = func(*args, **kwargs)
                    success = True
                    error_message = None
                except Exception as e:
                    result = None
                    success = False
                    error_message = str(e)
                    raise
                finally:
                    end_time = time.time()
                    memory_after = process.memory_info().rss / 1024 / 1024
                    cpu_after = process.cpu_percent()
                    
                    metric = PerformanceMetrics(
                        operation=operation_name,
                        start_time=start_time,
                        end_time=end_time,
                        memory_before=memory_before,
                        memory_after=memory_after,
                        cpu_percent=(cpu_before + cpu_after) / 2,
                        success=success,
                        error_message=error_message
                    )
                    
                    self.metrics.append(metric)
                    self.operation_stats[operation_name].append(metric)
                    
                    if len(self.metrics) % 100 == 0:
                        self._cleanup_old_metrics()
                
                return result
            return wrapper
        return decorator
    
    def _cleanup_old_metrics(self, max_metrics: int = 1000):
        """?ㅻ옒??硫뷀듃由??뺣━"""
        if len(self.metrics) > max_metrics:
            self.metrics = self.metrics[-max_metrics:]

class CacheStrategy:
    """?ㅼ링 罹먯떆 ?꾨왂"""
    
    def __init__(self, memory_cache_size: int = 256, disk_cache_dir: str = "caches/performance"):
        self.memory_cache = {}
        self.memory_cache_size = memory_cache_size
        self.disk_cache_dir = Path(disk_cache_dir)
        self.disk_cache_dir.mkdir(parents=True, exist_ok=True)
        self.access_times = {}
        self.cache_stats = defaultdict(int)
        
    def _generate_cache_key(self, func_name: str, args: tuple, kwargs: dict) -> str:
        """罹먯떆 ???앹꽦"""
        try:
            key_data = f"{func_name}_{str(args)}_{str(sorted(kwargs.items()))}"
            return str(hash(key_data))
        except Exception:
            return f"{func_name}_{time.time()}"
    
    def memory_cache_get(self, key: str) -> Optional[Any]:
        """硫붾え由?罹먯떆?먯꽌 媛?몄삤湲?""
        if key in self.memory_cache:
            self.access_times[key] = time.time()
            self.cache_stats['memory_hits'] += 1
            return self.memory_cache[key]
        self.cache_stats['memory_misses'] += 1
        return None
    
    def memory_cache_set(self, key: str, value: Any):
        """硫붾え由?罹먯떆?????""
        if len(self.memory_cache) >= self.memory_cache_size:
            self._evict_lru_memory()
        
        self.memory_cache[key] = value
        self.access_times[key] = time.time()
        
    def _evict_lru_memory(self):
        """LRU 諛⑹떇?쇰줈 硫붾え由?罹먯떆 ?쒓굅"""
        if not self.access_times:
            return
            
        lru_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
        del self.memory_cache[lru_key]
        del self.access_times[lru_key]
    
    def disk_cache_get(self, key: str) -> Optional[Any]:
        """?붿뒪??罹먯떆?먯꽌 媛?몄삤湲?""
        cache_file = self.disk_cache_dir / f"{key}.pickle"
        try:
            if cache_file.exists():
                with open(cache_file, 'rb') as f:
                    self.cache_stats['disk_hits'] += 1
                    return pickle.load(f)
        except Exception as e:
            logger.error(f"?붿뒪??罹먯떆 ?쎄린 ?ㅽ뙣: {e}")
        
        self.cache_stats['disk_misses'] += 1
        return None
    
    def disk_cache_set(self, key: str, value: Any):
        """?붿뒪??罹먯떆?????""
        cache_file = self.disk_cache_dir / f"{key}.pickle"
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(value, f, protocol=pickle.HIGHEST_PROTOCOL)
        except Exception as e:
            logger.error(f"?붿뒪??罹먯떆 ?곌린 ?ㅽ뙣: {e}")
    
    def cached_function(self, use_disk: bool = False, ttl: int = 3600):
        """?⑥닔 寃곌낵 罹먯떛 ?곗퐫?덉씠??""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                cache_key = self._generate_cache_key(func.__name__, args, kwargs)
                
                # 硫붾え由?罹먯떆 ?뺤씤
                result = self.memory_cache_get(cache_key)
                if result is not None:
                    return result
                
                # ?붿뒪??罹먯떆 ?뺤씤 (?듭뀡)
                if use_disk:
                    result = self.disk_cache_get(cache_key)
                    if result is not None:
                        self.memory_cache_set(cache_key, result)
                        return result
                
                # ?⑥닔 ?ㅽ뻾
                result = func(*args, **kwargs)
                
                # 罹먯떆?????
                self.memory_cache_set(cache_key, result)
                if use_disk:
                    self.disk_cache_set(cache_key, result)
                
                return result
            return wrapper
        return decorator

class ParallelProcessor:
    """蹂묐젹 泥섎━ 理쒖쟻??""
    
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers or min(32, (os.cpu_count() or 1) + 4)
        self.thread_executor = ThreadPoolExecutor(max_workers=self.max_workers)
        self.process_executor = ProcessPoolExecutor(max_workers=min(self.max_workers, os.cpu_count() or 1))
    
    async def parallel_async(self, func: Callable, items: List[Any], chunk_size: int = None) -> List[Any]:
        """鍮꾨룞湲?蹂묐젹 泥섎━"""
        if chunk_size is None:
            chunk_size = max(1, len(items) // self.max_workers)
        
        chunks = [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]
        
        tasks = []
        for chunk in chunks:
            task = asyncio.create_task(self._process_chunk_async(func, chunk))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        return [item for sublist in results for item in sublist]
    
    async def _process_chunk_async(self, func: Callable, chunk: List[Any]) -> List[Any]:
        """泥?겕 鍮꾨룞湲?泥섎━"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.thread_executor, self._process_chunk_sync, func, chunk)
    
    def _process_chunk_sync(self, func: Callable, chunk: List[Any]) -> List[Any]:
        """泥?겕 ?숆린 泥섎━"""
        return [func(item) for item in chunk]
    
    def parallel_dataframe(self, df: pd.DataFrame, func: Callable, n_cores: int = None) -> pd.DataFrame:
        """DataFrame 蹂묐젹 泥섎━"""
        if n_cores is None:
            n_cores = min(os.cpu_count() or 1, 4)
        
        chunk_size = len(df) // n_cores
        if chunk_size == 0:
            return func(df)
        
        chunks = [df.iloc[i:i + chunk_size] for i in range(0, len(df), chunk_size)]
        
        with ProcessPoolExecutor(max_workers=n_cores) as executor:
            results = list(executor.map(func, chunks))
        
        return pd.concat(results, ignore_index=True)

class BatchProcessor:
    """諛곗튂 泥섎━ 理쒖쟻??""
    
    def __init__(self, batch_size: int = 1000, auto_flush: bool = True):
        self.batch_size = batch_size
        self.auto_flush = auto_flush
        self.batches = defaultdict(list)
        self.processors = {}
        
    def add_processor(self, name: str, processor_func: Callable):
        """諛곗튂 ?꾨줈?몄꽌 ?깅줉"""
        self.processors[name] = processor_func
    
    def add_to_batch(self, batch_name: str, item: Any):
        """諛곗튂???꾩씠??異붽?"""
        self.batches[batch_name].append(item)
        
        if self.auto_flush and len(self.batches[batch_name]) >= self.batch_size:
            self.flush_batch(batch_name)
    
    def flush_batch(self, batch_name: str) -> List[Any]:
        """諛곗튂 泥섎━ ?ㅽ뻾"""
        if batch_name not in self.batches or not self.batches[batch_name]:
            return []
        
        if batch_name not in self.processors:
            logger.error(f"諛곗튂 ?꾨줈?몄꽌 '{batch_name}'媛 ?깅줉?섏? ?딆쓬")
            return []
        
        batch_items = self.batches[batch_name].copy()
        self.batches[batch_name].clear()
        
        try:
            return self.processors[batch_name](batch_items)
        except Exception as e:
            logger.error(f"諛곗튂 泥섎━ ?ㅽ뙣 '{batch_name}': {e}")
            return []
    
    def flush_all(self) -> Dict[str, List[Any]]:
        """紐⑤뱺 諛곗튂 泥섎━"""
        results = {}
        for batch_name in list(self.batches.keys()):
            results[batch_name] = self.flush_batch(batch_name)
        return results

class MemoryPool:
    """硫붾え由?? 愿由?""
    
    def __init__(self, obj_factory: Callable, max_size: int = 100):
        self.obj_factory = obj_factory
        self.max_size = max_size
        self.pool = deque()
        self.created_count = 0
        self.reused_count = 0
    
    def get_object(self):
        """媛앹껜 媛?몄삤湲?""
        if self.pool:
            self.reused_count += 1
            return self.pool.popleft()
        else:
            self.created_count += 1
            return self.obj_factory()
    
    def return_object(self, obj):
        """媛앹껜 諛섑솚"""
        if len(self.pool) < self.max_size:
            # 媛앹껜 珥덇린??(?꾩슂??寃쎌슦)
            if hasattr(obj, 'reset'):
                obj.reset()
            self.pool.append(obj)
        else:
            # ???媛??李⑤㈃ 媛앹껜 ??젣
            del obj
    
    def get_stats(self) -> Dict[str, int]:
        """? ?듦퀎"""
        return {
            'pool_size': len(self.pool),
            'created_count': self.created_count,
            'reused_count': self.reused_count,
            'reuse_ratio': self.reused_count / max(1, self.created_count + self.reused_count)
        }

class PerformanceOptimizer:
    """?듯빀 ?깅뒫 理쒖쟻??留ㅻ땲?"""
    
    def __init__(self):
        self.tracker = PerformanceTracker()
        self.cache = CacheStrategy()
        self.parallel = ParallelProcessor()
        self.batch = BatchProcessor()
        self.memory_pools = {}
        
    def create_memory_pool(self, name: str, obj_factory: Callable, max_size: int = 100):
        """硫붾え由?? ?앹꽦"""
        self.memory_pools[name] = MemoryPool(obj_factory, max_size)
    
    def get_object(self, pool_name: str):
        """硫붾え由???먯꽌 媛앹껜 媛?몄삤湲?""
        if pool_name in self.memory_pools:
            return self.memory_pools[pool_name].get_object()
        raise ValueError(f"硫붾え由?? '{pool_name}'??議댁옱?섏? ?딆쓬")
    
    def return_object(self, pool_name: str, obj):
        """硫붾え由????媛앹껜 諛섑솚"""
        if pool_name in self.memory_pools:
            self.memory_pools[pool_name].return_object(obj)
    
    def optimize_dataframe_operations(self, df: pd.DataFrame) -> pd.DataFrame:
        """DataFrame ?묒뾽 理쒖쟻??""
        with self.tracker.track_operation("dataframe_optimization"):
            # 硫붾え由??ъ슜??理쒖쟻??
            for col in df.select_dtypes(include=['object']).columns:
                if df[col].nunique() / len(df) < 0.5:
                    df[col] = df[col].astype('category')
            
            # ?섏튂???곗씠???ㅼ슫罹먯뒪??
            for col in df.select_dtypes(include=['int']).columns:
                df[col] = pd.to_numeric(df[col], downcast='integer')
            
            for col in df.select_dtypes(include=['float']).columns:
                df[col] = pd.to_numeric(df[col], downcast='float')
            
            return df
    
    def get_performance_report(self) -> Dict[str, Any]:
        """?깅뒫 蹂닿퀬???앹꽦"""
        report = {
            'timestamp': time.time(),
            'total_operations': len(self.tracker.metrics),
            'operation_stats': {},
            'cache_stats': self.cache.cache_stats,
            'memory_pool_stats': {name: pool.get_stats() for name, pool in self.memory_pools.items()},
            'recommendations': []
        }
        
        # ?묒뾽蹂??듦퀎
        for op_name, metrics in self.tracker.operation_stats.items():
            if metrics:
                durations = [m.duration for m in metrics]
                memory_deltas = [m.memory_delta for m in metrics]
                
                report['operation_stats'][op_name] = {
                    'count': len(metrics),
                    'avg_duration': sum(durations) / len(durations),
                    'max_duration': max(durations),
                    'avg_memory_delta': sum(memory_deltas) / len(memory_deltas),
                    'success_rate': sum(1 for m in metrics if m.success) / len(metrics)
                }
        
        # 沅뚯옣?ы빆 ?앹꽦
        self._generate_recommendations(report)
        
        return report
    
    def _generate_recommendations(self, report: Dict[str, Any]):
        """?깅뒫 媛쒖꽑 沅뚯옣?ы빆 ?앹꽦"""
        recommendations = report['recommendations']
        
        # 罹먯떆 ?⑥쑉??寃??
        cache_stats = report['cache_stats']
        if cache_stats['memory_misses'] > cache_stats['memory_hits'] * 2:
            recommendations.append("硫붾え由?罹먯떆 ?ш린瑜??섎━嫄곕굹 罹먯떆 ?꾨왂??媛쒖꽑?섏꽭??")
        
        # 硫붾え由?? ?⑥쑉??寃??
        for pool_name, stats in report['memory_pool_stats'].items():
            if stats['reuse_ratio'] < 0.5:
                recommendations.append(f"硫붾え由?? '{pool_name}'???ъ궗?⑸쪧????뒿?덈떎. ? ?ш린瑜?議곗젙?섏꽭??")
        
        # ?먮┛ ?묒뾽 ?앸퀎
        for op_name, stats in report['operation_stats'].items():
            if stats['avg_duration'] > 1.0:  # 1珥??댁긽
                recommendations.append(f"?묒뾽 '{op_name}'???ㅽ뻾 ?쒓컙??源곷땲?? 蹂묐젹 泥섎━瑜?怨좊젮?섏꽭??")

# ?꾩뿭 ?깅뒫 理쒖쟻???몄뒪?댁뒪
global_performance_optimizer = PerformanceOptimizer()

def optimize_performance():
    """?깅뒫 理쒖쟻???ㅽ뻾"""
    logger.info("?깅뒫 理쒖쟻???쒖옉...")
    
    try:
        # 媛鍮꾩? 而щ젆??
        collected = gc.collect()
        logger.info(f"媛鍮꾩? 而щ젆???꾨즺: {collected}媛?媛앹껜 ?뺣━")
        
        # 硫붾え由?? 珥덇린??
        global_performance_optimizer.create_memory_pool(
            'dataframe', 
            lambda: pd.DataFrame(), 
            max_size=50
        )
        
        global_performance_optimizer.create_memory_pool(
            'dict', 
            lambda: {}, 
            max_size=100
        )
        
        logger.info("?깅뒫 理쒖쟻???꾨즺")
        
    except Exception as e:
        logger.error(f"?깅뒫 理쒖쟻???ㅽ뙣: {e}")

if __name__ == "__main__":
    optimize_performance()
    
    # ?깅뒫 蹂닿퀬??異쒕젰
    report = global_performance_optimizer.get_performance_report()
    print(json.dumps(report, indent=2, ensure_ascii=False))

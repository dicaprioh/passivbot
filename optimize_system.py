#!/usr/bin/env python3
"""
PassivBot ?듯빀 由ъ냼??理쒖쟻???쒖뒪??
Integrated Resource Optimization System for PassivBot
"""

import os
import sys
import time
import json
import logging
import gc
import psutil
import tracemalloc
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

# ?꾩옱 ?붾젆?좊━瑜?Python 寃쎈줈??異붽?
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# 濡쒓퉭 ?ㅼ젙
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/optimization.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class IntegratedOptimizer:
    """?듯빀 理쒖쟻???쒖뒪??""
    
    def __init__(self):
        self.process = psutil.Process()
        self.optimization_history = []
        self.start_time = time.time()
        self.baseline_metrics = None
        
        # 理쒖쟻???ㅼ젙
        self.settings = {
            'gc_threshold': (700, 10, 10),
            'memory_limit_mb': 2048,
            'cpu_limit_percent': 80,
            'cache_cleanup_interval': 3600,  # 1?쒓컙
            'monitoring_interval': 30  # 30珥?
        }
        
    def initialize_optimization(self):
        """理쒖쟻??珥덇린??""
        logger.info("PassivBot ?듯빀 理쒖쟻???쒖뒪??珥덇린??以?..")
        
        try:
            # 踰좎씠?ㅻ씪??硫뷀듃由??섏쭛
            self.baseline_metrics = self._collect_metrics()
            logger.info(f"踰좎씠?ㅻ씪??硫뷀듃由? CPU {self.baseline_metrics['cpu_percent']:.1f}%, "
                       f"硫붾え由?{self.baseline_metrics['memory_mb']:.1f}MB")
            
            # 湲곕낯 理쒖쟻???곸슜
            self._apply_basic_optimizations()
            
            # 硫붾え由?異붿쟻 ?쒖옉
            tracemalloc.start()
            
            logger.info("理쒖쟻???쒖뒪??珥덇린???꾨즺")
            return True
            
        except Exception as e:
            logger.error(f"理쒖쟻??珥덇린???ㅽ뙣: {e}")
            return False
    
    def _collect_metrics(self) -> Dict[str, float]:
        """?쒖뒪??硫뷀듃由??섏쭛"""
        try:
            memory_info = self.process.memory_info()
            
            return {
                'timestamp': time.time(),
                'cpu_percent': self.process.cpu_percent(),
                'memory_mb': memory_info.rss / 1024 / 1024,
                'memory_percent': self.process.memory_percent(),
                'threads': self.process.num_threads(),
                'open_files': len(self.process.open_files()) if hasattr(self.process, 'open_files') else 0
            }
        except Exception as e:
            logger.error(f"硫뷀듃由??섏쭛 ?ㅽ뙣: {e}")
            return {}
    
    def _apply_basic_optimizations(self):
        """湲곕낯 理쒖쟻???곸슜"""
        try:
            # 媛鍮꾩? 而щ젆??理쒖쟻??
            gc.set_threshold(*self.settings['gc_threshold'])
            logger.info(f"GC ?꾧퀎媛??ㅼ젙: {self.settings['gc_threshold']}")
            
            # ?섍꼍 蹂??理쒖쟻??
            os.environ['PYTHONUNBUFFERED'] = '1'
            os.environ['OPENBLAS_NUM_THREADS'] = '1'
            os.environ['MKL_NUM_THREADS'] = '1'
            os.environ['NUMEXPR_MAX_THREADS'] = '1'
            
            # pandas 理쒖쟻??(?덈뒗 寃쎌슦)
            try:
                import pandas as pd
                pd.set_option('mode.copy_on_write', True)
                pd.set_option('compute.use_bottleneck', True)
                pd.set_option('compute.use_numexpr', True)
                logger.info("Pandas 理쒖쟻???곸슜")
            except ImportError:
                pass
            
            # matplotlib 理쒖쟻??(?덈뒗 寃쎌슦)
            try:
                import matplotlib
                matplotlib.use('Agg')  # GUI ?녿뒗 諛깆뿏??
                logger.info("Matplotlib 理쒖쟻???곸슜")
            except ImportError:
                pass
                
        except Exception as e:
            logger.error(f"湲곕낯 理쒖쟻???ㅽ뙣: {e}")
    
    def optimize_memory(self) -> Dict[str, Any]:
        """硫붾え由?理쒖쟻??""
        logger.info("硫붾え由?理쒖쟻???ㅽ뻾 以?..")
        
        before_metrics = self._collect_metrics()
        
        try:
            # 媛鍮꾩? 而щ젆???ㅽ뻾
            collected = gc.collect()
            
            # 硫붾え由??ъ슜???뺤씤
            after_metrics = self._collect_metrics()
            
            memory_saved = before_metrics.get('memory_mb', 0) - after_metrics.get('memory_mb', 0)
            
            result = {
                'timestamp': datetime.now().isoformat(),
                'objects_collected': collected,
                'memory_before_mb': before_metrics.get('memory_mb', 0),
                'memory_after_mb': after_metrics.get('memory_mb', 0),
                'memory_saved_mb': memory_saved,
                'success': True
            }
            
            logger.info(f"硫붾え由?理쒖쟻???꾨즺: {collected}媛?媛앹껜 ?뺣━, {memory_saved:.1f}MB ?덉빟")
            return result
            
        except Exception as e:
            logger.error(f"硫붾え由?理쒖쟻???ㅽ뙣: {e}")
            return {'success': False, 'error': str(e)}
    
    def optimize_cpu(self) -> Dict[str, Any]:
        """CPU 理쒖쟻??""
        logger.info("CPU 理쒖쟻???ㅽ뻾 以?..")
        
        try:
            before_cpu = self.process.cpu_percent()
            
            # ?꾨줈?몄뒪 ?곗꽑?쒖쐞 議곗젙 (Windows)
            if os.name == 'nt':
                try:
                    import psutil
                    self.process.nice(psutil.NORMAL_PRIORITY_CLASS)
                except:
                    pass
            
            # ?좎떆 ?湲?
            time.sleep(1)
            after_cpu = self.process.cpu_percent()
            
            result = {
                'timestamp': datetime.now().isoformat(),
                'cpu_before': before_cpu,
                'cpu_after': after_cpu,
                'success': True
            }
            
            logger.info(f"CPU 理쒖쟻???꾨즺: {before_cpu:.1f}% -> {after_cpu:.1f}%")
            return result
            
        except Exception as e:
            logger.error(f"CPU 理쒖쟻???ㅽ뙣: {e}")
            return {'success': False, 'error': str(e)}
    
    def cleanup_cache(self) -> Dict[str, Any]:
        """罹먯떆 ?뺣━"""
        logger.info("罹먯떆 ?뺣━ ?ㅽ뻾 以?..")
        
        try:
            cache_dirs = [
                'caches',
                '__pycache__',
                '.pytest_cache',
                'logs'
            ]
            
            total_size_before = 0
            total_size_after = 0
            files_removed = 0
            
            for cache_dir in cache_dirs:
                if os.path.exists(cache_dir):
                    size_before = self._get_directory_size(cache_dir)
                    removed = self._cleanup_directory(cache_dir)
                    size_after = self._get_directory_size(cache_dir)
                    
                    total_size_before += size_before
                    total_size_after += size_after
                    files_removed += removed
            
            size_saved = total_size_before - total_size_after
            
            result = {
                'timestamp': datetime.now().isoformat(),
                'files_removed': files_removed,
                'size_before_mb': total_size_before / 1024 / 1024,
                'size_after_mb': total_size_after / 1024 / 1024,
                'size_saved_mb': size_saved / 1024 / 1024,
                'success': True
            }
            
            logger.info(f"罹먯떆 ?뺣━ ?꾨즺: {files_removed}媛??뚯씪, {size_saved/1024/1024:.1f}MB ?덉빟")
            return result
            
        except Exception as e:
            logger.error(f"罹먯떆 ?뺣━ ?ㅽ뙣: {e}")
            return {'success': False, 'error': str(e)}
    
    def _get_directory_size(self, directory: str) -> int:
        """?붾젆?좊━ ?ш린 怨꾩궛"""
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    if os.path.exists(filepath):
                        total_size += os.path.getsize(filepath)
        except Exception:
            pass
        return total_size
    
    def _cleanup_directory(self, directory: str, max_age_hours: int = 24) -> int:
        """?붾젆?좊━ ?뺣━"""
        removed_count = 0
        current_time = time.time()
        
        try:
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    
                    if os.path.exists(filepath):
                        file_age = current_time - os.path.getmtime(filepath)
                        
                        # ?ㅻ옒???뚯씪?닿굅???꾩떆 ?뚯씪 ??젣
                        if (file_age > max_age_hours * 3600 or 
                            filename.endswith(('.tmp', '.temp', '.log.old'))):
                            try:
                                os.remove(filepath)
                                removed_count += 1
                            except Exception:
                                pass
                                
        except Exception:
            pass
            
        return removed_count
    
    def run_full_optimization(self) -> Dict[str, Any]:
        """?꾩껜 理쒖쟻???ㅽ뻾"""
        logger.info("?꾩껜 理쒖쟻???ㅽ뻾 ?쒖옉...")
        
        start_time = time.time()
        results = {}
        
        try:
            # 1. 硫붾え由?理쒖쟻??
            results['memory'] = self.optimize_memory()
            
            # 2. CPU 理쒖쟻??
            results['cpu'] = self.optimize_cpu()
            
            # 3. 罹먯떆 ?뺣━
            results['cache'] = self.cleanup_cache()
            
            # 4. 理쒖쥌 硫뷀듃由??섏쭛
            final_metrics = self._collect_metrics()
            
            # 5. 媛쒖꽑 ?④낵 怨꾩궛
            if self.baseline_metrics:
                improvement = {
                    'memory_improvement_mb': self.baseline_metrics.get('memory_mb', 0) - final_metrics.get('memory_mb', 0),
                    'cpu_improvement': self.baseline_metrics.get('cpu_percent', 0) - final_metrics.get('cpu_percent', 0),
                    'threads_reduction': self.baseline_metrics.get('threads', 0) - final_metrics.get('threads', 0)
                }
                results['improvement'] = improvement
            
            results['duration'] = time.time() - start_time
            results['final_metrics'] = final_metrics
            results['success'] = True
            
            logger.info(f"?꾩껜 理쒖쟻???꾨즺 ({results['duration']:.1f}珥?")
            
            # 理쒖쟻???덉뒪?좊━??異붽?
            self.optimization_history.append(results)
            
            return results
            
        except Exception as e:
            logger.error(f"?꾩껜 理쒖쟻???ㅽ뙣: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_optimization_report(self) -> Dict[str, Any]:
        """理쒖쟻??蹂닿퀬???앹꽦"""
        current_metrics = self._collect_metrics()
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'system_info': {
                'python_version': sys.version,
                'platform': sys.platform,
                'cpu_count': psutil.cpu_count(),
                'total_memory_gb': psutil.virtual_memory().total / 1024 / 1024 / 1024
            },
            'current_metrics': current_metrics,
            'baseline_metrics': self.baseline_metrics,
            'optimization_count': len(self.optimization_history),
            'uptime_hours': (time.time() - self.start_time) / 3600,
            'recommendations': self._generate_recommendations(current_metrics)
        }
        
        if self.baseline_metrics and current_metrics:
            report['improvement_summary'] = {
                'memory_saved_mb': self.baseline_metrics.get('memory_mb', 0) - current_metrics.get('memory_mb', 0),
                'cpu_improvement': self.baseline_metrics.get('cpu_percent', 0) - current_metrics.get('cpu_percent', 0),
                'memory_improvement_percent': ((self.baseline_metrics.get('memory_mb', 0) - current_metrics.get('memory_mb', 0)) / 
                                             max(self.baseline_metrics.get('memory_mb', 1), 1)) * 100
            }
        
        return report
    
    def _generate_recommendations(self, metrics: Dict[str, float]) -> List[str]:
        """理쒖쟻??沅뚯옣?ы빆 ?앹꽦"""
        recommendations = []
        
        if metrics.get('memory_percent', 0) > 80:
            recommendations.append("硫붾え由??ъ슜?됱씠 ?믪뒿?덈떎. ?뺢린?곸씤 媛鍮꾩? 而щ젆?섏쓣 ?ㅽ뻾?섏꽭??")
        
        if metrics.get('cpu_percent', 0) > 90:
            recommendations.append("CPU ?ъ슜?됱씠 ?믪뒿?덈떎. 諛깃렇?쇱슫???묒뾽??以꾩씠嫄곕굹 ?꾨줈?몄뒪瑜?遺꾩궛?섏꽭??")
        
        if metrics.get('threads', 0) > 50:
            recommendations.append("?ㅻ젅???섍? 留롮뒿?덈떎. ?ㅻ젅??? ?ш린瑜?議곗젙?섏꽭??")
        
        if len(self.optimization_history) == 0:
            recommendations.append("泥?踰덉㎏ 理쒖쟻?붾? ?ㅽ뻾?섏뿬 ?쒖뒪???깅뒫??媛쒖꽑?섏꽭??")
        
        return recommendations

def main():
    """硫붿씤 ?ㅽ뻾 ?⑥닔"""
    print("=" * 60)
    print("        PassivBot ?듯빀 由ъ냼??理쒖쟻???쒖뒪??)
    print("=" * 60)
    
    # 濡쒓렇 ?붾젆?좊━ ?앹꽦
    os.makedirs('logs', exist_ok=True)
    
    # 理쒖쟻???쒖뒪??珥덇린??
    optimizer = IntegratedOptimizer()
    
    if not optimizer.initialize_optimization():
        print("??理쒖쟻???쒖뒪??珥덇린???ㅽ뙣")
        return
    
    print("??理쒖쟻???쒖뒪??珥덇린???꾨즺")
    
    try:
        # ?꾩껜 理쒖쟻???ㅽ뻾
        print("\n?뵩 ?꾩껜 理쒖쟻???ㅽ뻾 以?..")
        results = optimizer.run_full_optimization()
        
        if results.get('success'):
            print("??理쒖쟻???꾨즺!")
            
            # 寃곌낵 異쒕젰
            if 'improvement' in results:
                improvement = results['improvement']
                print(f"\n?뱤 媛쒖꽑 ?④낵:")
                print(f"   硫붾え由??덉빟: {improvement['memory_improvement_mb']:+.1f} MB")
                print(f"   CPU 媛쒖꽑: {improvement['cpu_improvement']:+.1f}%")
                
            if 'memory' in results and results['memory']['success']:
                memory = results['memory']
                print(f"   媛鍮꾩? 而щ젆?? {memory['objects_collected']}媛?媛앹껜 ?뺣━")
                
            if 'cache' in results and results['cache']['success']:
                cache = results['cache']
                print(f"   罹먯떆 ?뺣━: {cache['files_removed']}媛??뚯씪, {cache['size_saved_mb']:.1f}MB ?덉빟")
        
        else:
            print(f"??理쒖쟻???ㅽ뙣: {results.get('error', '?????녿뒗 ?ㅻ쪟')}")
        
        # 理쒖쟻??蹂닿퀬???앹꽦
        print("\n?뱥 理쒖쟻??蹂닿퀬???앹꽦 以?..")
        report = optimizer.get_optimization_report()
        
        # 蹂닿퀬?????
        report_file = f"logs/optimization_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"?뱞 蹂닿퀬????? {report_file}")
        
        # 沅뚯옣?ы빆 異쒕젰
        if report.get('recommendations'):
            print("\n?뮕 沅뚯옣?ы빆:")
            for i, rec in enumerate(report['recommendations'], 1):
                print(f"   {i}. {rec}")
        
        print("\n??由ъ냼??理쒖쟻???꾨즺!")
        
    except KeyboardInterrupt:
        print("\n?좑툘 ?ъ슜?먯뿉 ?섑빐 以묐떒??)
    except Exception as e:
        print(f"\n???ㅻ쪟 諛쒖깮: {e}")
        logger.error(f"硫붿씤 ?ㅽ뻾 ?ㅻ쪟: {e}")

if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""
Simple concurrent load tester using requests + ThreadPoolExecutor.
Usage:
  python scripts/load_test.py --host http://localhost:5000 --endpoints /api/prix,/api/comparaison --concurrency 10 --requests 100
"""
import argparse
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from statistics import mean, median
from datetime import datetime


def worker(session, url, attempts=3):
    for attempt in range(attempts):
        start = time.perf_counter()
        try:
            r = session.get(url, timeout=10)
            elapsed = (time.perf_counter() - start) * 1000.0
            return (r.status_code, elapsed, None)
        except Exception as e:
            err = e
            elapsed = (time.perf_counter() - start) * 1000.0
            if attempt + 1 == attempts:
                return (None, elapsed, str(err))
            time.sleep(0.1)


def run_load_test(host, endpoints, concurrency, per_endpoint_requests):
    results = {}
    session = requests.Session()

    for ep in endpoints:
        url = host.rstrip('/') + ep
        durations = []
        statuses = {}
        errors = 0

        tasks = []
        total = per_endpoint_requests
        start_time = time.perf_counter()
        with ThreadPoolExecutor(max_workers=concurrency) as ex:
            futures = [ex.submit(worker, session, url) for _ in range(total)]
            for fut in as_completed(futures):
                status, elapsed, err = fut.result()
                if err:
                    errors += 1
                else:
                    durations.append(elapsed)
                    statuses[status] = statuses.get(status, 0) + 1
        duration = time.perf_counter() - start_time

        results[ep] = {
            'requests': total,
            'errors': errors,
            'statuses': statuses,
            'duration_s': round(duration, 3),
            'rps': round(total / duration if duration > 0 else 0, 2),
            'min_ms': round(min(durations), 2) if durations else None,
            'p50_ms': round(median(durations), 2) if durations else None,
            'p95_ms': round(sorted(durations)[int(len(durations)*0.95)-1], 2) if durations else None,
            'max_ms': round(max(durations), 2) if durations else None,
        }

    return results


def print_and_save(results):
    now = datetime.utcnow().isoformat() + 'Z'
    out_lines = [f'Load test run: {now}']
    for ep, r in results.items():
        out_lines.append(f'Endpoint: {ep}')
        out_lines.append(f"  Requests: {r['requests']}, Errors: {r['errors']}, Duration: {r['duration_s']}s, RPS: {r['rps']}")
        out_lines.append(f"  Statuses: {r['statuses']}")
        out_lines.append(f"  Latency ms: min={r['min_ms']} p50={r['p50_ms']} p95={r['p95_ms']} max={r['max_ms']}")

    txt = '\n'.join(out_lines)
    print(txt)
    path = 'scripts/load_test_results.txt'
    with open(path, 'a', encoding='utf-8') as f:
        f.write(txt + '\n\n')


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--host', default='http://127.0.0.1:5000')
    p.add_argument('--endpoints', default='/api/prix,/api/comparaison')
    p.add_argument('--concurrency', type=int, default=10)
    p.add_argument('--requests', type=int, default=100)
    return p.parse_args()


def main():
    args = parse_args()
    endpoints = [e if e.startswith('/') else '/' + e for e in args.endpoints.split(',')]
    results = run_load_test(args.host, endpoints, args.concurrency, args.requests)
    print_and_save(results)


if __name__ == '__main__':
    main()

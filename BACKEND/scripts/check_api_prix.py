#!/usr/bin/env python3
"""Quick check of /api/prix to capture status and body for debugging."""
import requests
import argparse

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--host', default='http://127.0.0.1:5000')
    p.add_argument('--endpoint', default='/api/prix')
    args = p.parse_args()
    url = args.host.rstrip('/') + args.endpoint
    try:
        r = requests.get(url, timeout=10)
        print('STATUS', r.status_code)
        try:
            print('JSON:', r.json())
        except Exception:
            print('TEXT:', r.text[:2000])
    except Exception as e:
        print('ERROR', e)

if __name__ == '__main__':
    main()

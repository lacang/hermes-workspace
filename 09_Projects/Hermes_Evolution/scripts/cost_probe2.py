"""只读：本地计费库按模型取实际 cost，供路由成本对照。"""
import sqlite3

for db in ['/opt/data/live_billing.db', '/opt/data/state.db']:
    print(f'=== {db} ===')
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    if 'live_billing' in db:
        for row in con.execute('SELECT day, model, tk, cost, api FROM daily ORDER BY day DESC LIMIT 20'):
            print('daily', row)
        for row in con.execute('SELECT model, COUNT(*), SUM(tk), SUM(cost) FROM snap GROUP BY model ORDER BY SUM(tk) DESC LIMIT 20'):
            print('snap', row)
    else:
        for row in con.execute('''SELECT model, billing_provider, COUNT(*), SUM(input_tokens), SUM(output_tokens),
                                    SUM(cache_read_tokens), SUM(cache_write_tokens),
                                    SUM(estimated_cost_usd), SUM(actual_cost_usd), cost_status
                             FROM session_model_usage GROUP BY model, billing_provider
                             ORDER BY SUM(input_tokens) DESC LIMIT 20'''):
            print('usage', row)
    con.close()

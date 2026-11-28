"""Verify authenticated, read-only Kite connectivity."""
from app.data.kite_client import KiteReadOnlyClient

def main():
    kite = KiteReadOnlyClient()
    profile = kite.client.profile()
    instruments = kite.instruments('NSE')
    print('Authenticated as:', profile.get('user_name', 'Kite user'))
    print('NSE instruments downloaded:', len(instruments))
    print('Read-only connectivity: OK')

if __name__ == '__main__':
    main()

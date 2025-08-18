import keyboard, requests, time, os
EMPIRE_API = os.environ.get('EMPIRE_API','http://127.0.0.1:8800')
def on_wake():
    print('Waked: type message then Enter:')
    t = input('> ')
    r = requests.post(f'{EMPIRE_API}/chat', json={'message': t})
    print('EMPIRE:', r.json().get('reply'))
def main():
    print('Press ctrl+space to wake.')
    keyboard.add_hotkey('ctrl+space', on_wake)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
if __name__=='__main__':
    main()

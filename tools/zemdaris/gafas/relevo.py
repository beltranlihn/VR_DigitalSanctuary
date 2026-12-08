import socket,struct,sys,time,subprocess
u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);u.bind(("127.0.0.1",9100));n=0
while True:
    try:
        c=socket.create_connection(("127.0.0.1",7001));c.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        while True:
            d=u.recv(65535);c.sendall(struct.pack(">H",len(d))+d);n+=1
    except OSError as e: print(e,flush=True);time.sleep(1)

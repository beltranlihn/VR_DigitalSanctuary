// TCP 127.0.0.1:7001 (marcos: 2 bytes de largo + datos) -> UDP 127.0.0.1:9000. Para manejar la app de las gafas por USB, sin wifi.
#include <arpa/inet.h>
#include <netinet/tcp.h>
#include <sys/socket.h>
#include <unistd.h>
static int leer(int s,unsigned char*b,int n){int k=0;while(k<n){int r=recv(s,b+k,n-k,0);if(r<=0)return 0;k+=r;}return 1;}
int main(){int l=socket(AF_INET,SOCK_STREAM,0),u=socket(AF_INET,SOCK_DGRAM,0),o=1;setsockopt(l,SOL_SOCKET,SO_REUSEADDR,&o,4);
struct sockaddr_in a={0};a.sin_family=AF_INET;a.sin_addr.s_addr=htonl(INADDR_LOOPBACK);a.sin_port=htons(7001);if(bind(l,(void*)&a,sizeof a))return 1;listen(l,1);
struct sockaddr_in d=a;d.sin_port=htons(9000);unsigned char h[2],b[65536];
for(;;){int c=accept(l,0,0);if(c<0)continue;setsockopt(c,IPPROTO_TCP,TCP_NODELAY,&o,4);while(leer(c,h,2)){int n=h[0]<<8|h[1];if(!leer(c,b,n))break;sendto(u,b,n,0,(void*)&d,sizeof d);}close(c);}}

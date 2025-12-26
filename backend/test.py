import socket
import geocoder
hostname = "10000.gov.tw"
print(geocoder.ip(socket.gethostbyname(hostname)))

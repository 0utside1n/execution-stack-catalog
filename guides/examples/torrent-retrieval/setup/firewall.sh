#!/bin/sh
# Blocks the home network for every container that shares this network. Fails closed:
# any error stops this container, and the apps wait until "verify" passes.
set -eu
IPT=iptables; $IPT -w -L OUTPUT >/dev/null 2>&1 || IPT=iptables-legacy
PRIVATE="10.0.0.0/8
172.16.0.0/12
192.168.0.0/16
169.254.0.0/16
100.64.0.0/10
0.0.0.0/8
224.0.0.0/4
240.0.0.0/4"
if [ "${1:-}" = verify ]; then
  for n in $PRIVATE; do $IPT -w -C OUTPUT -d "$n" -j DROP; done
  $IPT -w -S INPUT | grep -q -- '-P INPUT DROP'
  [ "$(cat /proc/sys/net/ipv6/conf/all/disable_ipv6 2>/dev/null || echo 1)" = 1 ]
  exit 0
fi
[ "$(cat /proc/sys/net/ipv6/conf/all/disable_ipv6 2>/dev/null || echo 1)" = 1 ] || { echo "IPv6 is on; refusing to start"; exit 1; }
$IPT -w -P INPUT DROP; $IPT -w -P OUTPUT DROP; $IPT -w -P FORWARD DROP
$IPT -w -F INPUT; $IPT -w -F OUTPUT
$IPT -w -A INPUT -i lo -j ACCEPT
$IPT -w -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
for p in ${WEB_PORTS:-8080 9696}; do $IPT -w -A INPUT -p tcp --dport "$p" -m conntrack --ctstate NEW -j ACCEPT; done
$IPT -w -A OUTPUT -o lo -j ACCEPT
$IPT -w -A OUTPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
for n in $PRIVATE; do $IPT -w -A OUTPUT -d "$n" -j DROP; done
$IPT -w -A OUTPUT -j ACCEPT
echo "home network blocked"
[ "${1:-}" = once ] || exec sleep infinity

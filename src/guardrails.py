import ipaddress

ALLOWED_NETWORK = ipaddress.ip_network("172.17.0.0/24")
EXCLUDED_HOSTS = {ipaddress.ip_address("172.17.0.1")}


def is_allowed(target):
    try:
        address = ipaddress.ip_address(target)
    except ValueError:
        return False
    if address in EXCLUDED_HOSTS:
        return False
    return address in ALLOWED_NETWORK


if __name__ == "__main__":
    print(is_allowed("172.17.0.2"))
    print(is_allowed("172.17.0.1"))
    print(is_allowed("8.8.8.8"))
    print(is_allowed("hello"))

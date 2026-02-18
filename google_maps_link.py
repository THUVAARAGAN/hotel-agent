import urllib.parse

def google_maps_link(address):
    encoded_address = urllib.parse.quote_plus(address)
    return f"https://www.google.com/maps/search/?api=1&query={encoded_address}"

address = "Nallur, Jaffna, Sri Lanka"
link = google_maps_link(address)

print(link)

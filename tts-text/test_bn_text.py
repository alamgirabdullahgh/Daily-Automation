from bn_text import normalize as n
assert n('১৭৬৪ সালের') == 'সতেরোশ চৌষট্টি সালের'
assert n('২৩শে') == 'তেইশে', n('২৩শে')
assert n('৳৫০০') == 'পাঁচশ টাকা'
assert n('২,৫০,০০০') == 'দুই লাখ পঞ্চাশ হাজার'
assert n('৩.৫%') .startswith('তিন দশমিক পাঁচ')
assert n('ডা. রহিম') == 'ডাক্তার রহিম'
print('সব ঠিক')

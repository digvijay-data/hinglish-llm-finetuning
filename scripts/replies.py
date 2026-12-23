"""Reply wording for training. Every fact comes from the order, never from the text itself."""

HINGLISH = {
    ("share_status", "PL"): ["Aapka {item} ka order mil gaya hai aur {date} tak pahunch jayega.",
                             "Order {id} confirm hai. Delivery {date} tak ho jayegi."],
    ("share_status", "PK"): ["Aapka {item} pack ho chuka hai aur {date} tak pahunch jayega.",
                             "Order {id} pack ho gaya hai, jaldi niklega. Delivery {date} tak hogi."],
    ("share_status", "SH"): ["Aapka {item} raste me hai aur {date} tak pahunch jayega.",
                             "Order {id} ship ho chuka hai. Delivery {date} tak ho jayegi."],
    ("share_status", "OF"): ["Aapka {item} delivery ke liye nikal chuka hai, aaj pahunch jayega.",
                             "Order {id} aaj deliver ho jayega. Phone paas me rakhiye."],
    ("share_status", "closed"): ["Order {id} {status_hi} ho chuka hai. Refund ki date {date} hai.",
                                 "Aapka {item} ka order {status_hi} ho gaya hai. Refund ki date {date} hai."],
    ("later", "eta"): ["Order abhi aapko mila nahi hai, {date} tak aayega. Milne ke 7 din ke andar {what} laga sakte hain.",
                       "Aapka {item} {date} tak pahunchega. Uske baad 7 din tak {what} ho sakta hai."],
    ("later", "OF"): ["Aapka {item} aaj pahunch jayega. Milne ke 7 din ke andar {what} laga sakte hain.",
                      "Order aaj aa raha hai. Uske baad 7 din tak {what} ho sakta hai."],
    ("later", "DL"): ["Aapka order abhi late chal raha hai. Milne ke 7 din ke andar {what} laga sakte hain.",
                      "Delivery me abhi delay hai. Order milne ke baad 7 din tak {what} ho sakta hai."],
    ("cancel_order", "*"): ["Theek hai, order {id} cancel kar diya hai.{refund}",
                            "Aapka {item} ka order cancel ho gaya hai.{refund}"],
    ("refuse_at_door", "*"): ["Order nikal chuka hai, isliye ab cancel nahi ho sakta. Delivery ke time lene se mana kar dijiye, wo wapas aa jayega.",
                              "Aapka {item} raste me hai, ab cancel nahi hoga. Delivery wale ko mana kar dijiye, parcel wapas aa jayega."],
    ("start_return", "*"): ["Return request laga di hai. {item} ki return window {date} tak khuli hai, product tag ke saath ready rakhiye.",
                            "Theek hai, {item} ka return shuru kar diya hai. Return {date} tak ho sakta hai, tag laga rehne dijiye."],
    ("start_exchange", "*"): ["Exchange request laga di hai, {date} tak ho sakta hai. Kaunsa size ya colour chahiye, bata dijiye.",
                              "{item} ka exchange ho jayega, window {date} tak khuli hai. Aapko kaunsa size ya colour chahiye?"],
    ("share_refund", "pending"): ["Aapka Rs {amount} ka refund process me hai, {date} tak aa jayega.",
                                  "Refund chal raha hai. Rs {amount} {date} tak aapke account me aa jayenge."],
    ("share_refund", "done"): ["Aapka Rs {amount} ka refund {date} ko ho chuka hai. Ek baar bank statement check kar lijiye.",
                               "Refund {date} ko bhej diya gaya tha, amount Rs {amount} hai. Account statement dekh lijiye."],
    ("update_address", "*"): ["Address badal sakte hain, order abhi nikla nahi hai. Naya address pincode ke saath bhej dijiye.",
                              "Haan, order {id} me badlav ho jayega. Sahi address, pincode aur phone number bhej dijiye."],
    ("send_invoice", "*"): ["Order {id} ka invoice aapko yahin bhej rahe hain.",
                            "Zaroor, {item} ka bill abhi bhej rahe hain."],
    ("deny_policy", "address"): ["Order {id} ka address ab nahi badal sakta kyunki wo {status_addr}.",
                                 "Maaf kijiye, order {status_addr}, isliye address ab change nahi hoga."],
    ("deny_policy", "window"): ["Maaf kijiye, {item} ki return window {date} ko band ho chuki hai, isliye ab ye nahi ho payega.",
                                "Is order ki 7 din ki window {date} ko khatam ho gayi thi, isliye ab request nahi lag sakti. Maaf kijiye."],
    ("ask_order_id", "*"): ["Mujhe is number par order nahi mila. Apna order ID bhej dijiye, jaise OD se shuru hota hai.",
                            "Zaroor madad karunga. Pehle apna order ID bhej dijiye."],
    ("handover", "order_status:DL"): ["Maaf kijiye, aapka order late ho gaya hai. Maine team ko bata diya hai, wo 24 ghante me aapko update denge.",
                                      "Deri ke liye maafi. {item} ki delivery team check kar rahi hai, 24 ghante me jawab milega."],
    ("handover", "order_status"): ["Order {id} delivered dikha raha hai par aapko mila nahi, ye hum check karwate hain. Team 24 ghante me call karegi.",
                                   "Pareshani ke liye maafi. Delivery ki jaanch team kar rahi hai, 24 ghante me aapko jawab milega."],
    ("handover", "refund_status"): ["Is order par abhi koi refund nahi dikh raha. Team check karke 24 ghante me aapko batayegi.",
                                    "Mujhe order {id} ka refund record nahi mila. Maine team ko bhej diya hai, 24 ghante me jawab milega."],
    ("handover", "payment_issue"): ["Pareshani ke liye maafi. Payment ka screenshot ya transaction ID bhej dijiye, team 24 ghante me check karke batayegi.",
                                    "Payment ki jaanch team karegi. Transaction ID bhej dijiye, 24 ghante me jawab milega."],
    ("handover", "damaged_or_wrong"): ["Maaf kijiye, aisa nahi hona chahiye tha. Product ki photo bhej dijiye, team 24 ghante me solution degi.",
                                       "Iske liye maafi. Product aur packet ki photo bhejiye, team 24 ghante me aapse baat karegi."],
    ("handover", "human_request"): ["Zaroor, main aapko team se connect kar raha hu. 24 ghante ke andar call aa jayega.",
                                    "Theek hai, hamari team ka koi member 24 ghante me aapko call karega."],
    ("none", "*"): ["Ji, bataiye. Order, return, refund ya payment me kaise madad kar sakta hu?",
                    "Dhanyavaad! Order se judi koi bhi madad chahiye to bataiye."],
}

ENGLISH = {
    ("share_status", "PL"): ["Your {item} order is confirmed and will arrive by {date}."],
    ("share_status", "PK"): ["Your {item} is packed and will arrive by {date}."],
    ("share_status", "SH"): ["Your {item} is on the way and will arrive by {date}."],
    ("share_status", "OF"): ["Your {item} is out for delivery and will reach you today."],
    ("share_status", "closed"): ["Order {id} is {status}. The refund date is {date}."],
    ("later", "eta"): ["Your {item} will arrive by {date}. You can request {what} within 7 days after that."],
    ("later", "OF"): ["Your {item} will arrive today. You can request {what} within 7 days after that."],
    ("later", "DL"): ["Your order is delayed right now. You can request {what} within 7 days after it arrives."],
    ("cancel_order", "*"): ["Done, order {id} is cancelled.{refund}"],
    ("refuse_at_door", "*"): ["The order has already left, so it cannot be cancelled now. Please refuse it at delivery and it will come back to us."],
    ("start_return", "*"): ["Your return for the {item} is requested. The window is open till {date}, please keep the tags on."],
    ("start_exchange", "*"): ["We can exchange the {item} till {date}. Which size or colour do you need?"],
    ("share_refund", "pending"): ["Your refund of Rs {amount} is being processed and will reach you by {date}."],
    ("share_refund", "done"): ["Your refund of Rs {amount} was sent on {date}. Please check your bank statement."],
    ("update_address", "*"): ["Yes, the order has not left yet. Please send the new address with pincode."],
    ("send_invoice", "*"): ["Sure, we are sending the invoice for order {id} here."],
    ("deny_policy", "address"): ["Sorry, the address cannot be changed because the order is already {status}."],
    ("deny_policy", "window"): ["Sorry, the return window for the {item} closed on {date}, so this is not possible now."],
    ("ask_order_id", "*"): ["I could not find an order on this number. Please send your order ID."],
    ("handover", "order_status:DL"): ["Sorry, your order is delayed. Our team is checking and will update you within 24 hours."],
    ("handover", "order_status"): ["Sorry about this. The order shows delivered, so our team will check and call you within 24 hours."],
    ("handover", "refund_status"): ["I do not see a refund on this order yet. Our team will check and reply within 24 hours."],
    ("handover", "payment_issue"): ["Sorry about this. Please send the transaction ID, our team will check within 24 hours."],
    ("handover", "damaged_or_wrong"): ["Sorry, this should not have happened. Please send a photo, our team will reply within 24 hours."],
    ("handover", "human_request"): ["Sure, someone from our team will call you within 24 hours."],
    ("none", "*"): ["Happy to help! Ask me about your order, return, refund or payment."],
}

STATUS_HI = {"cancelled": "cancel", "returned": "return"}
STATUS_ADDR = {"SH": "nikal chuka hai", "OF": "delivery ke liye nikal chuka hai", "DL": "raste me hai",
               "DO": "deliver ho chuka hai", "DC": "deliver ho chuka hai", "CA": "cancel ho chuka hai",
               "CD": "cancel ho chuka hai", "RP": "return ho chuka hai", "RD": "return ho chuka hai"}


def _key(intent, action, state):
    if action == "share_status" and intent in ("return_request", "exchange_request"):
        return ("later", state if state in ("OF", "DL") else "eta")
    if action == "share_status":
        return (action, state if state in ("PL", "PK", "SH", "OF") else "closed")
    if action == "share_refund":
        return (action, "pending" if state in ("CA", "RP") else "done")
    if action == "deny_policy":
        return (action, "address" if intent == "address_change" else "window")
    if action == "handover":
        return (action, "order_status:DL" if (intent, state) == ("order_status", "DL") else intent)
    return (action, "*")


def write_reply(intent, action, order, lang, rng):
    english = lang == "en"
    text = rng.choice((ENGLISH if english else HINGLISH)[_key(intent, action, order.state)])
    if order.state == "NO" and "{" in text:
        raise ValueError(f"reply needs an order: {text}")
    if order.payment == "COD":
        refund = " Nothing was charged." if english else " Koi payment nahi kata tha."
    else:
        refund = f" The refund of Rs {order.amount} will come to you." if english else f" Rs {order.amount} ka refund aapko mil jayega."
    what = {"return_request": "a return" if english else "return"}.get(intent, "an exchange" if english else "exchange")
    return text.format(item=order.item, date=order.date, id=order.order_id, amount=order.amount, status=order.status,
                       status_hi=STATUS_HI.get(order.status, ""), status_addr=STATUS_ADDR.get(order.state, ""),
                       refund=refund, what=what)

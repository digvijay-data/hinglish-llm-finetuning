"""Phrase banks for training messages. {o} = order ID, {n} = a number of days, {i} = what the customer calls the item.

The hand-written dev and test messages live in data/handwritten and are never copied from here.
"""

HINGLISH = {
    "order_status": """mera {i} kab tak milega
{i} kahan hai mera
mera {i} abhi tak nahi aaya
{i} ki delivery kab hogi
{i} ka status batao
{n} din ho gaye {i} nahi mila
mera order kab aayega
order kahan hai mera
mera order {o} kahan tak aaya
{o} ka status batao
{o} kab deliver hoga
delivery kab hogi
tracking dikhao meri
mujhe tracking id chahiye
order ship hua kya
abhi tak order dispatch nahi hua
{n} din ho gaye order nahi aaya
{n} din se wait kar raha hu, kab milega
kitne din lagenge delivery me
order late kyu hai
delivery me itni deri kyu ho rahi hai
parcel kab tak pahuchega
aaj delivery hogi ya kal
courier wala kab aayega
mera saaman abhi tak nahi mila
delivery date nikal gayi lekin order nahi aaya
order delivered dikha raha hai par mujhe mila nahi
delivered ka message aaya lekin parcel nahi mila
{o} delivered bata raha hai, mere paas to aaya nahi
guard ke paas bhi nahi hai parcel, delivered kaise ho gaya
kya mera order nikal gaya
order kis city me pahucha hai
mera order pahunchne me kitna time hai
jaldi bhejo na, urgent chahiye mujhe
kal tak mil jayega kya mujhe
order place ho gaya tha na mera
order ki koi khabar nahi hai
status update do order ka
mera wala packet nikla kya
packing hui ki nahi abhi
kab bhejoge mera order
ghar pe kab tak pahuch jayega samaan
delivery boy ka phone nahi aaya abhi tak
subah se intezar kar raha hu parcel ka
har baar delivery ki date aage badha dete ho
{o} ek hi jagah atka hua hai {n} din se
order ka kya scene hai
function hai ghar me, tab tak aa jayega kya order""",
    "cancel_order": """{i} cancel karna hai
{i} nahi chahiye mujhe
{i} ka order cancel karo
{i} galti se order ho gaya, cancel karo
ab {i} nahi lena mujhe
order cancel karna hai
mera order cancel kar do
{o} cancel karo
{o} cancel kar dijiye please
mujhe order nahi chahiye
ab ye nahi chahiye mujhe, cancel kar do
galti se order ho gaya, cancel karna hai
order cancel kaise kare
kya mai order cancel kar sakta hu
ship hone se pehle cancel kar do
dusri jagah se le liya, cancel kar do isko
bahut late ho gaya, ab cancel kar do
{n} din ho gaye, ab nahi chahiye, cancel
order rok do, mat bhejo
is order ko band karo
mujhe lena hi nahi hai ab ye
plan badal gaya, order cancel karwana hai
galat item order kar diya, cancel kar do
galat size order ho gaya, ise cancel karke dusra lunga
bacche ne galti se order kar diya
do order ho gaye, ek cancel kar do
raste me hai to bhi cancel karna hai
delivery mat karna, mujhe nahi chahiye
order wapas bula lo, nahi lena
mai parcel accept nahi karunga, cancel kar do
kal wala order cancel karna tha
ghar wale mana kar rahe hai, cancel karo
abhi order kiya tha {o}, cancel kar dena
cancel ka button nahi mil raha
order cancel hua ki nahi mera
cancel request daali thi uska kya hua
shehar se bahar hu, delivery mat bhejna, cancel karo
mehnga lag raha hai, nahi lena, order hata do
{o} ko rok do please
nahi chahiye bhai, cancel
paise nahi hai abhi, order cancel kar do
iske badle dusra order karunga, ye cancel karo""",
    "return_request": """{i} return karna hai
{i} pasand nahi aaya, wapas karna hai
mujhe {i} wapas karna hai
{i} achha nahi hai, return kar lo
{i} ka return kab tak ho sakta hai
return karna hai
mujhe ye product return karna hai
{o} return karna hai
return kaise kare
return pickup kab hoga
pasand nahi aaya, return kar do
wapas karna hai ye
ye wapas le lo
product achha nahi hai, wapas karna hai
kapda achha nahi hai, return karna hai
photo jaisa nahi hai, return karna chahta hu
quality kharab hai, return lelo
return request daalni hai
return policy kya hai, mujhe wapas karna hai
{n} din pehle mila tha, return ho sakta hai kya
{n} din ho gaye mile hue, ab return hoga kya
mujhe nahi rakhna ye, wapas bhejna hai
wapas karke paise chahiye
isko return karke refund de do
gift tha par unhe achha nahi laga, return karna hai
rang achha nahi laga, wapas karna hai
return ke liye kisi ko bhejo
pickup wala kab aayega return ke liye
return option nahi dikh raha
ek baar bhi use nahi kiya, wapas le lo
jaisa dikhaya tha waisa nahi hai, wapas lo
order mil jaye phir return kar sakta hu kya
abhi delivery nahi hui, milne ke baad return hoga na
mujhe isse wapas lautana hai
{o} wapas karna hai mujhe
zarurat nahi hai ab iski, return kar lo
bahar tha isliye late ho gaya, return kar do
maal ghatiya hai, wapas uthao
packet khola bhi nahi hai, return karna hai
behen ko achha nahi laga, return karna hai
return lagwa do bhai
material bahut halka hai, nahi chahiye, wapas lo""",
    "exchange_request": """{i} exchange karna hai
{i} chhota hai, bada bhejo
{i} fit nahi aaya, size badal do
{i} dusre colour me chahiye, badal do
{i} ka size badalna hai mujhe
exchange karna hai
size exchange karna hai
{o} exchange karna hai
size chhota hai, bada bhej do
size bada hai, chhota chahiye
mujhe XL chahiye L ki jagah
ek size upar ka chahiye
size badal do please
fitting achhi nahi hai, dusra size do
ye fit nahi ho raha, badal do
dusra colour mil sakta hai kya iske badle
colour change karna hai, black chahiye
exchange kaise hoga
isko badal ke dusra bhej do
tight hai bahut, size badalna hai
loose hai, chhote size se exchange karo
return nahi, exchange chahiye
{n} din pehle aaya tha, size badal sakte ho kya
number 7 ki jagah 8 chahiye jute ka
kamar pe tight hai, bada size do
order abhi raste me hai, size badal sakte hai kya
milne ke baad exchange ho jayega kya
size ka doubt hai, exchange ka option hai na
bacche ko fit nahi aaya, bada size chahiye
lambai kam hai, bada size bhejo
size galat order kar diya tha maine, exchange kar do
{o} ka size badalna hai
isi me dusra rang chahiye mujhe, exchange kar do
paise wapas nahi, bas size badal do
juta chota hai, exchange karwana hai
exchange pickup kab hoga
exchange request lagao
replace karke large size bhejo
S size aaya pehenne me chhota hai, M chahiye
pet pe tang hai, badal ke bada do""",
    "refund_status": """{i} ka refund nahi aaya
{i} return kiya tha, refund kab milega
{i} cancel kiya tha, paise nahi aaye
{i} ke paise wapas kab aayenge
refund kab aayega
mera refund kahan hai
{o} ka refund kab milega
refund nahi aaya abhi tak
{n} din ho gaye refund nahi mila
refund ka status batao
paise wapas kab milenge
order cancel kiya tha, paise nahi aaye
return kar diya, refund kab hoga
mera paisa wapas karo, return ho chuka hai
refund bank me kab tak aayega
refund initiate hua kya
cancel kiye {n} din ho gaye, paisa nahi mila
cancelled order ka paisa kab aayega
refund upi me aayega ya bank me
refund account me nahi aaya
pickup ho gaya tha, ab refund do
refund ho gaya kya mera
refund me itna time kyu lag raha hai
return pickup ke baad refund kitne din me milta hai
mere paise kab lautaoge
paisa abhi tak credit nahi hua
refund bol rahe ho ho gaya par mila nahi
{o} cancel hua tha, refund batao
return complete ho gaya par paise nahi mile
kitna refund milega aur kab
mujhe mera refund chahiye jaldi
wapas kiye hue saman ka paisa kab doge
refund pending dikha raha hai
refund ka message aaya par paise nahi
bank me check kiya, refund nahi hai
{n} din me refund bola tha, kahan hai
cancel order ka amount wapas aaya kya
returned order ka refund check karo
refund atka hua hai mera""",
    "payment_issue": """{i} ka payment ho gaya par order confirm nahi hua
{i} ke paise do baar kat gaye
{i} order karte waqt paisa kat gaya, order nahi hua
payment kat gaya par order nahi hua
paise kat gaye lekin order nahi dikh raha
account se paise kat gaye, order fail ho gaya
do baar payment ho gaya
double payment cut gaya {o} ka
payment fail bata raha hai par paisa kat gaya
upi se paise gaye, order confirm nahi hua
paisa debit ho gaya order nahi bana
payment ho gaya lekin pending dikha raha hai
{o} ka payment do baar kata hai
card se paise kat gaye do baar
prepaid order tha, phir bhi cash maang rahe hai
online payment kar diya tha, delivery wala paise maang raha hai
zyada paise kaat liye mujhse
extra charge kyu lagaya
gpay se payment kiya par order nahi aaya list me
phonepe se paisa gaya, order nahi mila
bank se paisa cut ho gaya, website pe failed likha hai
transaction fail hui par amount kat gaya
payment successful hai par order confirm nahi
ek hi order ke liye 2 baar paise liye
payment ka issue hai, paise chale gaye
order place karte waqt paise kat gaye aur page band ho gaya
paise kate hai par confirmation message nahi aaya
bill se zyada paisa kata hai
delivery wale ne zyada paise le liye
cod me extra paise maang liye
payment atak gaya hai, paisa account se nikal gaya
net banking se payment kiya, order nahi bana
mera paisa kat gaya bhai, order kahan hai koi order hi nahi bana
{o} ka paisa de chuka hu phir bhi unpaid dikha raha hai
emi do baar kat gayi""",
    "damaged_or_wrong": """{i} tuta hua aaya hai
{i} kharab hai
{i} chal nahi raha
{i} mangaya tha kuch aur aa gaya
{i} me problem hai, kharab piece hai
{i} phata hua mila
tuta hua product mila
product damaged aaya hai
galat product bhej diya
{o} me galat item aaya hai
maine kuch aur mangaya tha, kuch aur aaya
fata hua kapda aaya hai
product kharab hai, chal nahi raha
defective piece bheja hai
box me saman kam hai
ek item missing hai
khaali dabba aaya hai
colour galat bhej diya
galat size bhej diya aapne, maine to M order kiya tha
purana maal bhej diya, use kiya hua hai
daag laga hua hai kapde pe
packet phata hua tha aur product bhi kharab
{o} toota hua nikla
screen tooti hui hai
kisi dusre ka order mujhe mil gaya
zip kharab hai
silai nikli hui hai
on hi nahi ho raha product
earphone ek side se chal nahi raha
duplicate product bheja hai
2 mangaye the 1 hi mila
product me scratch hai bahut
chappal alag alag size ki hai dono
leak ho raha hai product
ganda product aaya hai, badbu aa rahi hai
galat order deliver hua hai
order kuch kiya tha aaya kuch
khola to tuta hua tha andar
sirf cover aaya, product nahi tha
button toota hua hai shirt ka
kaam nahi karta ye, kharab nikla
mere order me dusri cheez aa gayi
chhed hai kapde me
saaman adhura aaya hai""",
    "address_change": """{i} ka address badalna hai
{i} dusri jagah bhejna hai, address badlo
{i} ghar ki jagah office bhej do
address change karna hai
{o} ka address badal do
delivery address galat hai
address galat daal diya maine
naya address dena hai
pincode galat hai, theek kar do
order dusre address pe bhej do
ghar shift ho gaya hai, address badalna hai
office pe delivery karwa do
mobile number badalna hai order me
phone number galat daal diya order me
flat number galat hai
address me landmark jodna hai
address update kar do please
{o} purane address pe ja raha hai, badal do
delivery location badalni hai
address kaise change kare
ship hone se pehle address theek kar do
gaon ke address pe bhejna hai ab
city galat select ho gayi
kya raste me address badal sakte hai
delivery dusri jagah karwani hai
dost ke ghar pe bhej do ye order
pata badalna hai mujhe
galat pata likh diya tha
gali number galat hai, sahi karo
address adhura hai mera, poora karna hai
mai abhi us address pe nahi hu, dusre pe bhejo
courier wale ko naya address bata do
delhi wale address pe nahi, noida wale pe bhejo
hostel ke address pe mangwana hai
contact number update karna hai delivery ke liye
aaj ghar band hai, dusre address pe de do
receiver ka naam aur address badal do""",
    "invoice_request": """{i} ka bill bhejo
{i} ka invoice chahiye mujhe
{i} ka gst bill chahiye
invoice chahiye
bill bhejo mera
{o} ka bill chahiye
{o} ka invoice bhejo
gst invoice chahiye mujhe
bill nahi mila parcel me
invoice download nahi ho raha
invoice kaise milega
order ka bill email kar do
warranty ke liye bill chahiye
office me bill dena hai, bhej do
mujhe is order ki receipt chahiye
receipt bhej do
pakka bill chahiye
bill ki pdf bhejo
company ke naam pe gst bill chahiye
purana bill kho gaya, dobara bhej do
tax invoice chahiye
invoice whatsapp pe bhej do
bill kahan milega
samaan ke saath bill nahi aaya
invoice me gst number dalwana hai
reimbursement ke liye invoice chahiye
bill mail nahi aaya
rasid chahiye khareed ki
bill ki copy do""",
    "human_request": """customer care se baat karni hai
kisi agent se baat karwao
mujhe insaan se baat karni hai
manager se baat karao
call back karo
mujhe phone karo
customer care number do
helpline number kya hai
bot se baat nahi karni
aap machine ho, kisi aadmi ko bulao
complaint karni hai upar tak
senior se baat karni hai
consumer forum me complaint karunga
legal notice bhejunga ab
koi sun nahi raha, manager ko bulao
{n} baar bol chuka hu, koi jawab nahi deta
mujhe executive se connect karo
baat karao kisi se jaldi
samajh nahi aa raha, phone pe baat karo
social media pe post kar dunga, kisi se baat karao
aapki service bekar hai, senior ko do
real person se baat karni hai
live agent chahiye
team me se kisi ko bolo mujhe call kare
bohot gussa aa raha hai, manager kahan hai
police complaint karunga, baat karao kisi se
owner ka number do""",
    "other": """{i} hai kya aapke paas
{i} ka price kya hai
{i} bahut achha hai, thank you
hello
hii
namaste ji
hey bhai
good evening
shukriya
thanks bhai
dhanyavaad aapka
theek hai
ok done
achha
bahut badhiya service hai
product bahut achha laga, thank you
maza aa gaya, product mast hai
kya aap bihar me delivery karte ho
delivery charge kitna hai
cod milta hai kya aapke yahan
aapki shop kahan hai
store kitne baje khulta hai
jacket hai kya aapke paas
naya stock kab aayega
koi discount chal raha hai kya
sale kab aayegi
coupon code hai kya koi
kya aap wholesale me dete ho
aaj mausam kaisa hai
ek shayari sunao
aapka naam kya hai
cricket ka score kya hai
aap kaise ho
job vacancy hai kya
sab theek hai, bas aise hi message kiya
galti se message chala gaya
koi baat nahi
haan ji
bye
paytm accept karte ho kya
kya size chart mil sakta hai
saree ka collection dikhao
hmm theek
mil gaya order, thank you
sab sahi hai, order mil gaya mujhe
prime minister kaun hai
kya aap order gift wrap karte ho""",
}

ENGLISH = {
    "order_status": """where is my {i}
my {i} has not arrived
where is my order
when will {o} be delivered
my order has not arrived yet
order is late, any update
it shows delivered but I never got it
please share tracking for my order
{n} days and still no delivery
has my order shipped""",
    "cancel_order": """cancel my {i} order
I want to cancel my order
please cancel {o}
cancel it, ordered by mistake
don't send it, I changed my mind
how do I cancel my order
I no longer need this order""",
    "return_request": """I want to return the {i}
I want to return this product
please arrange a return for {o}
how do I return it, I did not like it
not as shown in the photo, want to return
can I still return this
take this back please""",
    "exchange_request": """exchange the {i} for a bigger size
I want to exchange the size
please exchange {o} for a larger size
too small, need one size up
can I get another colour instead
it does not fit, please replace the size
exchange for medium please""",
    "refund_status": """refund for the {i} not received
where is my refund
refund for {o} not received
when will I get my money back for the cancelled order
I returned it {n} days ago, no refund yet
refund status please
refund not credited to my bank""",
    "payment_issue": """money deducted but order failed
I was charged twice
payment done but order not confirmed
charged twice for {o}
payment failed but amount was debited
I already paid online but he is asking for cash""",
    "damaged_or_wrong": """the {i} is damaged
{i} stopped working
I got the wrong item
product is damaged
{o} arrived broken
one item is missing from the box
it is not working, defective piece
you sent the wrong colour""",
    "address_change": """I need to change my delivery address
wrong address on {o}, please update
please deliver to my office address
change the pincode for my order
update my phone number on the order""",
    "invoice_request": """send me the bill for the {i}
please send the invoice
I need the bill for {o}
need a GST invoice
where can I download the invoice
send me the receipt""",
    "human_request": """I want to talk to a person
connect me to an agent
call me back please
let me speak to your manager
I will file a complaint, give me your senior""",
    "other": """hello
thank you so much
ok thanks
do you deliver to Goa
do you have winter jackets
what are your store timings
great product, loved it
who won the match""",
}

# What customers call each item. The shop's own name ("Silk Saree") is only one of them.
ITEM_WORDS = {
    "Cotton Kurta": ["kurta", "cotton kurta", "kurte"], "Running Shoes": ["shoes", "joote", "juta", "running shoes"],
    "Silk Saree": ["saree", "sari", "silk saree"], "Denim Jeans": ["jeans", "pant"], "Wrist Watch": ["watch", "ghadi"],
    "Bluetooth Earphones": ["earphones", "earphone", "bluetooth"], "Steel Bottle": ["bottle", "steel bottle"],
    "Leather Wallet": ["wallet", "purse"], "Printed Bedsheet": ["bedsheet", "chadar"], "Kids T-Shirt": ["tshirt", "t-shirt"],
    "Kolhapuri Chappal": ["chappal", "kolhapuri"], "Phone Charger": ["charger", "phone charger"], "Backpack": ["bag", "backpack"],
    "Winter Jacket": ["jacket"], "Formal Shirt": ["shirt", "formal shirt"], "Handbag": ["handbag", "purse", "bag"],
}

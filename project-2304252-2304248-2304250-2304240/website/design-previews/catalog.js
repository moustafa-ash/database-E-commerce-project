export const directions = [
  null,
  ['The Roastery','المحمصة','Espresso tones and editorial typography','درجات القهوة وحروف بطابع المجلات'],
  ['Midnight Brew','قهوة منتصف الليل','Dark photography and copper details','صور داكنة ولمسات نحاسية'],
  ['Daily Dose','جرعة اليوم','Bold lettering and a playful mascot','حروف جريئة وشخصية مرحة'],
  ['Bayt Al-Bun','بيت البن','An illustrated Alexandrian coffeehouse','مقهى سكندري برسوم مستوحاة من المدينة'],
  ['Cloud Coffee','قهوة السحاب','Soft sage and a product-first layout','أخضر هادئ وتصميم يبرز المنتجات']
]

export const categories = [
  ['All','الكل'], ['Hot coffee','قهوة ساخنة'], ['Iced coffee','قهوة مثلجة'],
  ['Espresso','إسبريسو'], ['Specialty','قهوة مختصة'], ['Beans','حبوب القهوة'],
  ['Flavored','بالنكهات'], ['Non-coffee','بدون قهوة'], ['Equipment','أدوات التحضير']
]

export const products = [
  [9,2,'Iced Latte','لاتيه مثلج',85,'Espresso over ice and cold milk.','إسبريسو مع الثلج والحليب البارد.'],
  [2,1,'Cappuccino','كابتشينو',70,'Espresso with creamy milk foam.','إسبريسو مع رغوة حليب كريمية.'],
  [33,5,'House Blend Beans','حبوب خلطة الدار',190,'Roasted espresso blend for daily brewing.','خلطة إسبريسو محمصة للتحضير اليومي.'],
  [50,7,'Iced Matcha','ماتشا مثلجة',100,'Chilled matcha with milk.','ماتشا باردة مع الحليب.'],
  [17,3,'House Espresso','إسبريسو الدار',45,'Concentrated house espresso.','إسبريسو مركز من خلطة الدار.'],
  [25,4,'Ethiopia V60','في ستين إثيوبيا',105,'Bright floral pour-over.','قهوة مقطرة إثيوبية بنفحات زهرية.'],
  [41,6,'Vanilla Latte','لاتيه فانيليا',90,'Espresso, milk and vanilla.','إسبريسو بالحليب والفانيليا.'],
  [64,8,'Gooseneck Kettle','غلاية عنق الإوزة',1400,'Precise pour-over kettle.','غلاية دقيقة لصب القهوة.'],
  [12,2,'Cold Brew','كولد برو',95,'Slow-steeped coffee served cold.','قهوة منقوعة ببطء تقدم باردة.']
].map(([id,category,en,ar,price,desc,arabic]) =>
  ({id,category,name:[en,ar],price,description:[desc,arabic]}))

export const zones = [
  ['Smouha','سموحة',25,20,35], ['Sidi Gaber','سيدي جابر',30,25,40],
  ['Gleem','جليم',35,30,45], ['Stanley','ستانلي',30,25,40],
  ['Roushdy','رشدي',35,30,45], ['El-Montaza','المنتزه',45,40,60]
]

// Surcharges in EGP over the base variant price.
const groups = {
  size: [['Size','الحجم'], ['Small','صغير',0], ['Medium','وسط',15], ['Large','كبير',30]],
  milk: [['Milk','الحليب'], ['Whole milk','حليب كامل الدسم',0], ['Oat milk','حليب الشوفان',15], ['Almond milk','حليب اللوز',15]],
  sugar: [['Sugar','السكر'], ['No sugar','بدون سكر',0], ['Light sugar','سكر خفيف',0], ['Regular sugar','سكر عادي',0]],
  shots: [['Espresso','الإسبريسو'], ['No extra shot','بدون جرعة إضافية',0], ['Extra shot','جرعة إضافية',15], ['Double extra shot','جرعتان إضافيتان',30]],
  weight: [['Weight','الوزن'], ['250 g','٢٥٠ جرام',0], ['500 g','٥٠٠ جرام',152], ['1 kg','١ كجم',437]],
  grind: [['Grind','درجة الطحن'], ['Whole bean','حبوب كاملة',0], ['Medium grind','طحن متوسط',0], ['Fine grind','طحن ناعم',0]]
}

export function options(product) {
  if (product.category === 8) return []
  if (product.category === 5) return [groups.weight, groups.grind]
  const result = [groups.size]
  if ([9,2,41,50].includes(product.id)) result.push(groups.milk)
  result.push(groups.sugar)
  if (product.category !== 7) result.push(groups.shots)
  return result
}

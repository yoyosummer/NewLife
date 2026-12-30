import Cocoa
struct Item: Decodable { let id: Int; let price: Int }
let data = try Data(contentsOf: URL(fileURLWithPath: "Assets/Bundles/Config/tbbreakfast.json"))
let price = try JSONDecoder().decode([Item].self, from: data).first { $0.id == 1 }!.price
let labels = ["阿婆早点","南川水果店","老周修车铺","好邻居便利店","南川里  03","招工","鲜肉包   \(price) 元","南川路","南巷","小公园","南川里","裁缝店","五金店","小吃店","理发店","南川书屋"]
let W=512, H=128
let rep=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:W,pixelsHigh:H*labels.count,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:rep)
for (i,label) in labels.enumerated() {
    let size:CGFloat=CGFloat(min(89,450/label.count))
    let attr:[NSAttributedString.Key:Any]=[.font:NSFont(name:"PingFangSC-Semibold",size:size) ?? NSFont.boldSystemFont(ofSize:size),.foregroundColor:NSColor.white,.kern:3]
    let text=NSAttributedString(string:label,attributes:attr)
    text.draw(at:NSPoint(x:(CGFloat(W)-text.size().width)/2,y:CGFloat(H*i)+(CGFloat(H)-text.size().height)/2))
}
try rep.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:"Assets/Runtime/Blockout/Resources/StreetSigns.png"))


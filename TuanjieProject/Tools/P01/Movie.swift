import AppKit
import AVFoundation
import ImageIO

let inputs = try String(contentsOfFile: "Shots/inputs.txt",encoding:.utf8)
    .components(separatedBy: .newlines).dropLast()
let out = URL(fileURLWithPath: "Shots/Walk.mp4")
if FileManager.default.fileExists(atPath:out.path) {try FileManager.default.removeItem(at:out)}
let writer = try AVAssetWriter(outputURL:out,fileType:.mp4)
let input = AVAssetWriterInput(mediaType:.video,outputSettings:[
    AVVideoCodecKey: AVVideoCodecType.h264,AVVideoWidthKey:960,AVVideoHeightKey:600,
    AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:4_000_000]])
let frames = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:input,sourcePixelBufferAttributes:[
    kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA,
    kCVPixelBufferWidthKey as String:960,kCVPixelBufferHeightKey as String:600,
    kCVPixelBufferCGImageCompatibilityKey as String:true,kCVPixelBufferCGBitmapContextCompatibilityKey as String:true])
writer.add(input)
guard writer.startWriting() else {fatalError(String(describing: writer.error))}
writer.startSession(atSourceTime:.zero)
let cream = NSColor(calibratedRed:1,green:0.97,blue:0.86,alpha:1)
let gold = NSColor(calibratedRed:1,green:0.73,blue:0.28,alpha:1)
func printAt(_ text:String,_ x:Int,_ size:CGFloat,_ color:NSColor){
    let attr:[NSAttributedString.Key:Any] = [.font:NSFont(name:"PingFangSC-Semibold",size:size) ?? NSFont.boldSystemFont(ofSize:size), .foregroundColor:color]
    let s=NSAttributedString(string:text,attributes:attr)
    s.draw(at:NSPoint(x:CGFloat(x),y:(60-s.size().height)/2))
}
for (i,keys) in inputs.enumerated() {
    while !input.isReadyForMoreMediaData {
        guard writer.status == .writing else {fatalError(String(describing:writer.error))}
        Thread.sleep(forTimeInterval:0.003)
    }
    autoreleasepool {
        var buf:CVPixelBuffer?
        CVPixelBufferPoolCreatePixelBuffer(nil,frames.pixelBufferPool!,&buf)
        let px=buf!
        CVPixelBufferLockBaseAddress(px,[])
        let ctx=CGContext(data:CVPixelBufferGetBaseAddress(px),width:960,height:600,bitsPerComponent:8,bytesPerRow:CVPixelBufferGetBytesPerRow(px),space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGBitmapInfo.byteOrder32Little.rawValue|CGImageAlphaInfo.premultipliedFirst.rawValue)!
        let file=URL(fileURLWithPath:String(format:"Shots/walk%04d.jpg",i))
        let source=CGImageSourceCreateWithURL(file as CFURL,nil)!
        ctx.draw(CGImageSourceCreateImageAtIndex(source,0,nil)!,in:CGRect(x:0,y:60,width:960,height:540))
        ctx.setFillColor(red:0.09,green:0.21,blue:0.22,alpha:1)
        ctx.fill(CGRect(x:0,y:0,width:960,height:60))
        ctx.setFillColor(gold.cgColor)
        ctx.fill(CGRect(x:0,y:57,width:CGFloat(960*(i+1))/CGFloat(inputs.count),height:3))
        NSGraphicsContext.current=NSGraphicsContext(cgContext:ctx,flipped:false)
        printAt("南川路    /    便利店经东巷回家",24,18,cream)
        printAt(keys == "CLICK" ? "鼠标点击寻路" : (keys.isEmpty ? "到达住宅口" : "键盘接管     "+keys.map{String($0)}.joined(separator:" + ")),396,20,gold)
        printAt("脚本回放   1×     "+String(format:"00:%02d",i/15)+"    P0.1",737,15,cream)
        NSGraphicsContext.current=nil
        CVPixelBufferUnlockBaseAddress(px,[])
        precondition(frames.append(px,withPresentationTime:CMTime(value:Int64(i),timescale:15)))
    }
}
input.markAsFinished()
let sem=DispatchSemaphore(value:0)
writer.finishWriting{sem.signal()}
sem.wait()
guard writer.status == .completed else {fatalError(String(describing:writer.error))}
print("Frames",inputs.count)
let generator=AVAssetImageGenerator(asset:AVURLAsset(url:out))
let pic=try generator.copyCGImage(at:CMTime(value:3,timescale:1),actualTime:nil)
try NSBitmapImageRep(cgImage:pic).representation(using:.jpeg,properties:[:])!.write(to:URL(fileURLWithPath:"Shots/Preview.jpg"))


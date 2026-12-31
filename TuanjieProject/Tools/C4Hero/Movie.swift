import AppKit
import AVFoundation
import ImageIO

let count=try FileManager.default.contentsOfDirectory(atPath:"Hero/Frames").filter{$0.hasSuffix(".jpg")}.count
let out = URL(fileURLWithPath: "Hero/Street.mp4")
if FileManager.default.fileExists(atPath:out.path) {try FileManager.default.removeItem(at:out)}
let writer = try AVAssetWriter(outputURL:out,fileType:.mp4)
let input = AVAssetWriterInput(mediaType:.video,outputSettings:[
    AVVideoCodecKey: AVVideoCodecType.h264,AVVideoWidthKey:1280,AVVideoHeightKey:720,
    AVVideoCompressionPropertiesKey:[AVVideoAverageBitRateKey:10_000_000]])
let frames = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput:input,sourcePixelBufferAttributes:[
    kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA,
    kCVPixelBufferWidthKey as String:1280,kCVPixelBufferHeightKey as String:720,
    kCVPixelBufferCGImageCompatibilityKey as String:true,kCVPixelBufferCGBitmapContextCompatibilityKey as String:true])
writer.add(input)
guard writer.startWriting() else {fatalError(String(describing: writer.error))}
writer.startSession(atSourceTime:.zero)
for i in 0..<count {
    while !input.isReadyForMoreMediaData {
        guard writer.status == .writing else {fatalError(String(describing:writer.error))}
        Thread.sleep(forTimeInterval:0.003)
    }
    autoreleasepool {
        var buf:CVPixelBuffer?
        CVPixelBufferPoolCreatePixelBuffer(nil,frames.pixelBufferPool!,&buf)
        let px=buf!
        CVPixelBufferLockBaseAddress(px,[])
        let ctx=CGContext(data:CVPixelBufferGetBaseAddress(px),width:1280,height:720,bitsPerComponent:8,bytesPerRow:CVPixelBufferGetBytesPerRow(px),space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGBitmapInfo.byteOrder32Little.rawValue|CGImageAlphaInfo.premultipliedFirst.rawValue)!
        let file=URL(fileURLWithPath:String(format:"Hero/Frames/%04d.jpg",i))
        let source=CGImageSourceCreateWithURL(file as CFURL,nil)!
        ctx.draw(CGImageSourceCreateImageAtIndex(source,0,nil)!,in:CGRect(x:0,y:0,width:1280,height:720))
        CVPixelBufferUnlockBaseAddress(px,[])
        precondition(frames.append(px,withPresentationTime:CMTime(value:Int64(i),timescale:24)))
    }
}
input.markAsFinished()
let sem=DispatchSemaphore(value:0)
writer.finishWriting{sem.signal()}
sem.wait()
guard writer.status == .completed else {fatalError(String(describing:writer.error))}
print("Frames",count)

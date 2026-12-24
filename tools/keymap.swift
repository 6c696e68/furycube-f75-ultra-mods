// Reads or changes the F75 Ultra key map over the VIA interface.
//   keymap read out.json
//   keymap set layer,row,col,hexcode ...
// Close every VIA tab first: two programs on the interface corrupt each other's replies.
import Foundation
import IOKit.hid

func die(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }
let args = Array(CommandLine.arguments.dropFirst())
guard args.count >= 2, ["read", "set"].contains(args[0]) else { die("keymap read out.json | keymap set layer,row,col,hexcode ...") }
var changes: [(l: Int, r: Int, c: Int, k: Int)] = []
if args[0] == "set" {
  for a in args.dropFirst() {
    let p = a.split(separator: ",").map(String.init)
    guard p.count == 4, let l = Int(p[0]), let r = Int(p[1]), let c = Int(p[2]), let k = Int(p[3], radix: 16),
      (0..<4).contains(l), (0..<6).contains(r), (0..<16).contains(c), (0...0xFFFF).contains(k) else { die("Sai cu phap: \(a)") }
    changes.append((l, r, c, k))
  }
}

let manager = IOHIDManagerCreate(kCFAllocatorDefault, 0)
IOHIDManagerSetDeviceMatching(manager, [kIOHIDVendorIDKey: 0x258a, kIOHIDProductIDKey: 0x10c,
  kIOHIDDeviceUsagePageKey: 0xff60, kIOHIDDeviceUsageKey: 0x61] as CFDictionary)
guard let dev = (IOHIDManagerCopyDevices(manager) as? Set<IOHIDDevice>)?.first else { die("Khong thay ban phim. Cam day USB.") }
guard IOHIDDeviceOpen(dev, 0) == 0 else { die("Khong mo duoc cong VIA.") }
let inbuf = UnsafeMutablePointer<UInt8>.allocate(capacity: 64)
var got: [UInt8]?
IOHIDDeviceRegisterInputReportCallback(dev, inbuf, 64, { _, _, _, _, _, p, n in got = Array(UnsafeBufferPointer(start: p, count: n)) }, nil)
IOHIDDeviceScheduleWithRunLoop(dev, CFRunLoopGetCurrent(), CFRunLoopMode.defaultMode.rawValue)

func ask(_ c: [UInt8], _ n: Int) -> [UInt8]? {
  got = nil
  let out = c + [UInt8](repeating: 0, count: 32 - c.count)
  IOHIDDeviceSetReport(dev, kIOHIDReportTypeOutput, 0, out, 32)
  let end = Date().addingTimeInterval(1)
  while Date() < end {
    CFRunLoopRunInMode(.defaultMode, 0.05, true)
    if let g = got { if Array(g.prefix(n)) == Array(c.prefix(n)) { return g }; got = nil }
  }
  return nil
}
func readKeymap() -> [Int] {
  var r: [UInt8] = []
  while r.count < 768 {
    // The firmware returns wrong data when one request crosses a layer (192 bytes), so never cross it.
    let n = min(28, 192 - r.count % 192)
    guard let a = ask([0x12, UInt8(r.count >> 8), UInt8(r.count & 255), UInt8(n)], 4) else { die("Ban phim khong tra loi. Dong het tab VIA roi thu lai.") }
    r += a[4..<(4 + n)]
  }
  return stride(from: 0, to: 768, by: 2).map { Int(r[$0]) << 8 | Int(r[$0 + 1]) }
}

if args[0] == "read" {
  let k = readKeymap()
  let layers = (0..<4).map { l in (0..<6).map { r in (0..<16).map { c in String(format: "%04X", k[l * 96 + r * 16 + c]) } } }
  let data = try! JSONSerialization.data(withJSONObject: ["layers": layers], options: [.prettyPrinted])
  guard FileManager.default.createFile(atPath: args[1], contents: data) else { die("Khong ghi duoc \(args[1])") }
  print("Da luu 4 layer vao \(args[1])")
} else {
  for x in changes where ask([5, UInt8(x.l), UInt8(x.r), UInt8(x.c), UInt8(x.k >> 8), UInt8(x.k & 255)], 4) == nil { print("Khong thay phan hoi khi ghi \(x)") }
  usleep(300_000)
  let k = readKeymap()
  var bad = 0
  for x in changes {
    let v = k[x.l * 96 + x.r * 16 + x.c]
    if v != x.k { bad += 1 }
    print(String(format: "layer %d hang %d cot %d = %04X %@", x.l, x.r, x.c, v, v == x.k ? "OK" : "KHONG KHOP"))
  }
  exit(bad == 0 ? 0 : 1)
}

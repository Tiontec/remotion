import Foundation
@main
struct PlotZoom {
    static func main() {
        for (a,b) in [(0.5,3.0),(3.0,0.5)] {
            var m = ZoomMotion(lower:0.5,upper:30,initial:CGFloat(a))
            m.tap(CGFloat(b))
            for j in 0...54 {
                print(a,Double(j)/60,Double(m.camera))
                m.advance(1/60)
            }
        }
    }
}

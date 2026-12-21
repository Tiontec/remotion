"""Original iPhone 14 Pro study, dimensions in mm. Posed in camera space with a depth buffer."""

import numpy as np
import moderngl as gl
from math import sin, cos, pi
import os

os.environ.setdefault("LP_NUM_THREADS", "2")
VERTEX = """#version 330
in vec3 position, normal;
in float mid;
in vec2 uv;
uniform mat3 rot;
uniform vec3 anchor;
uniform vec2 offset;
uniform float focus,dist;
out vec3 p,n,loc;
out vec2 tex;
flat out int mat;
void main(){
 p=rot*(position-anchor);
 n=rot*normal;loc=position;tex=uv;mat=int(mid);
 float depth=dist-p.z;
 vec2 xy=offset+focus*p.xy/depth;
 gl_Position=vec4((xy/vec2(540,720)-1.)*depth,depth*1.0008-2.,depth);
}
"""
FRAG = """#version 330
in vec3 p,n,loc;
in vec2 tex;
flat in int mat;
uniform float time,dist;
uniform sampler2D screen;
out vec4 outColor;
float bell(float x,float w){return exp(-x*x/(w*w));}
float spot(vec2 v,float r){return exp(-dot(v,v)/(r*r));}
float disk(float r,float k,float e){return 1.-smoothstep(k-e,k+e,r);}
void main(){
 vec3 N=normalize(n),V=normalize(vec3(0.,0.,dist)-p);
 vec3 R=reflect(-V,N);
 float fres=pow(max(1.-abs(dot(V,N)),0.),3.);
 vec3 ice=vec3(.67,.77,1.),pink=vec3(.96,.78,1.);
 float angle=.075*time+0.4;
 vec3 A=vec3(cos(angle),sin(angle),.12), B=vec3(-sin(angle),cos(angle),.23);
 float x=dot(R,A), y=dot(R,B);
 vec3 chrome=vec3(.08,.065,.135)+.28*vec3(.84,.77,.99)*smoothstep(-.5,.45,-y)+
     bell(x-.47,.07)*ice*.94+bell(x+.6,.14)*pink*.77+bell(x+.62,.013)*ice*.55+
     bell(y-.45,.038)*pink*.64+bell(y+.8,.17)*ice*.58+
     vec3(bell(y-.87,.02)*.87+fres*.36);
 float sweep=R.x*.77+R.y*.37+.36*sin(time*1.7)+.006*loc.x;
 float s=bell(sweep,.58), t=bell(sweep+.30,.13);
 vec3 base=vec3(.14,.115,.21)+.68*s*vec3(.48,.43,.52)+.096*t+ice*.3*fres;
 vec3 c=base;
 if (mat==1 || mat==11){
    c=chrome*(mat==1?1.:.54)+.038*base;
 } else if(mat==2){
    c=vec3(.012,.013,.021)+.013*chrome;
 } else if(mat==3){
    float h=length(max(abs(loc.xy-vec2(23.5,24.4))-vec2(9.,10.),0.));
    c*=1.-.4*bell(h,12.);
 } else if(mat==4){
    c=.72*base+.14*chrome+.05*t;
    float d=min(length(loc.xy-vec2(14.28,14.28)),min(length(loc.xy-vec2(14.28,33.52)),length(loc.xy-vec2(32.12,23.9))));
    c*=1.-.64*bell(max(0.,d-7.),1.38);
 } else if(mat==5){
    // Coated glass over a folded lens stack. Multiple internal pupils shift with incidence.
    float r=length(tex); vec2 d=tex-R.xy*.068;
    float q=length(d);
    c=vec3(.031,.029,.042)*(1.+.15*sin(312.*r));
    c+=chrome*.11*bell(r-.934,.024)+.19*bell(r-.987,.006);
    c=mix(c,vec3(.007,.012,.022),disk(q,.57,.015));
    c+=vec3(.025,.055,.15)*bell(q-.46,.012)+vec3(.08,.064,.154)*bell(q-.55,.025);
    c+=vec3(.18,.12,.34)*bell(q-.305,.026)*(.45+d.x);
    c+=vec3(.12,.2,.4)*bell(q-.30,.006)*(.4-d.y);
    c+=vec3(.13,.12,.32)*bell(q-.22,.009)*(.5+d.x);
    c+=vec3(.0,.08,.13)*spot(d,.34);
    vec2 v=d+.065*R.xy;
    c+=vec3(.06,.36,.51)*spot(v-vec2(.11,.05),.091);
    c+=vec3(.36,.2,.85)*spot(v+vec2(.09,.077),.089);
    c+=ice*spot((d+vec2(.12,.24))*vec2(.45,1.75),.070);
    c+=ice*spot(d-vec2(.20,.13),.038);
    c+=.052*s*ice+.055*fres+.055*bell(r-.615,.011);
    float stripe=R.x*.91+R.y*.47+.5*sin(time*1.9)+.165*tex.x+.114*tex.y;
    c+=ice*(.09*bell(stripe,.19)+.075*smoothstep(.0,.022,stripe)*bell(stripe,.08));
    c+=pink*bell(stripe-.52,.02)*.08;
 } else if(mat==6){
    c=vec3(.66,.61,.63)+.26*chrome+.048*cos(44.*length(tex))+.28*spot(tex,.48);
 } else if(mat==7){
    c=vec3(.045,.04,.065)+.022*chrome;
 } else if(mat==8){
    vec2 tc=vec2(1.-(loc.x-3.18)/65.09,(loc.y-3.19)/141.08);
    c=texture(screen,tc).rgb+.07*bell(sweep,.25)*ice+fres*.15;
 } else if(mat==9){ c=vec3(.008,.009,.018)+vec3(.04,.05,.1)*spot((loc.xy-vec2(28.,7.1)),.6); }
 else if(mat==10){c=vec3(.073,.060,.088)+.1*base;}
 outColor=vec4(c,1.);
}
"""


def matrix(yaw, pitch, roll):
    y, x, z = np.deg2rad([yaw, pitch, roll])
    return (
        np.array([[cos(z), -sin(z), 0], [sin(z), cos(z), 0], [0, 0, 1]])
        @ np.array([[1, 0, 0], [0, cos(x), -sin(x)], [0, sin(x), cos(x)]])
        @ np.array([[cos(y), 0, sin(y)], [0, 1, 0], [-sin(y), 0, cos(y)]])
    )


class Shape:
    def __init__(self):
        self.data = []

    def shell(self, x, y, w, h, r, steps, axis=2, slices=22):
        # A sequence of machined cross-sections, radius offset, elevation and face material.
        a = np.concatenate([np.linspace(i * pi / 2, (i + 1) * pi / 2, slices + 1) for i in range(4)])
        u = np.stack((np.cos(a), np.sin(a)), 1)
        side = np.repeat([[1, 1], [-1, 1], [-1, -1], [1, -1]], slices + 1, 0)
        N = len(a)

        def layer(off, z):
            return np.column_stack(
                ([x, y] + side * ([w / 2 - r, h / 2 - r]) + u * (r + off), np.full(N, z))
            )

        def output(q, n, m):
            q = q[:, [2, 0, 1]] if axis == 0 else (q[:, [0, 2, 1]] if axis == 1 else q)
            n = n[:, [2, 0, 1]] if axis == 0 else (n[:, [0, 2, 1]] if axis == 1 else n)
            return np.column_stack((q, n, np.full(len(q), m), u))

        sign = np.sign(steps[-1][1] - steps[0][1])
        for i, (off, z, material) in enumerate(steps):
            q = layer(off, z)
            if i > 0:
                on, zn, _ = steps[i - 1]
                norm = np.column_stack((u * abs(z - zn), np.full(N, (on - off) * sign)))
                norm /= np.linalg.norm(norm, axis=1)[:, None]
                v = output(prev, norm, material)
                k = output(q, norm, material)
                self.data.append(
                    np.stack(
                        [
                            v,
                            k,
                            np.roll(v, -1, axis=0),
                            np.roll(v, -1, axis=0),
                            k,
                            np.roll(k, -1, axis=0),
                        ],
                        1,
                    ).reshape(-1, 9)
                )
            prev = q
        for off, z, m, f in [(*steps[0], -sign), (*steps[-1], sign)]:
            v = output(layer(off, z), np.tile([0, 0, f], (N, 1)), m)
            center = v.mean(0)
            center[6] = m
            self.data.append(
                np.stack([v, np.roll(v, -1, axis=0), np.tile(center, (N, 1))], 1).reshape(-1, 9)
            )

    def circle(self, x, y, r, z0, z1, m):
        self.shell(x, y, r * 2, r * 2, r, [(0, z0, m), (0, z1, m)], slices=29)

    def build(self):
        bx, by = 35.725, 73.73
        self.shell(
            bx,
            by,
            71.45,
            147.46,
            12.35,
            [
                (-0.36, -3.92, 2),
                (-0.14, -3.76, 1),
                (0, -3.35, 11),
                (0, 3.35, 1),
                (-0.10, 3.59, 11),
                (-0.20, 3.68, 1),
                (-0.31, 3.73, 2),
            ],
        )
        self.shell(bx, by, 70.12, 146.13, 11.9, [(-0.1, 3.69, 2), (0, 3.81, 1), (-0.12, 3.925, 3)])
        self.shell(bx, by, 65.09, 141.08, 9.4, [(0, -3.926, 8), (0, -3.965, 8)])
        self.shell(bx, 7.06, 20.69, 5.95, 2.975, [(0, -3.97, 9), (0, -3.985, 9)])
        self.shell(bx, 1.01, 14.4, 0.57, 0.27, [(0, -3.95, 9), (0, -3.99, 9)])
        self.shell(
            23.155,
            23.9,
            41.93,
            43.42,
            12.4,
            [
                (0, 3.92, 4),
                (-0.8, 4.15, 4),
                (-1.5, 5.04, 4),
                (-2.0, 5.52, 4),
                (-2.48, 5.69, 4),
                (-2.6, 5.775, 4),
            ],
        )
        for x, y in [(14.28, 14.28), (14.28, 33.52), (32.12, 23.9)]:
            self.shell(
                x,
                y,
                15.61,
                15.61,
                7.805,
                [
                    (0.12, 5.74, 2),
                    (0.05, 5.92, 2),
                    (-0.05, 6.08, 1),
                    (-0.15, 7.77, 1),
                    (-0.20, 7.95, 1),
                    (-0.34, 8.04, 11),
                    (-0.57, 8.08, 1),
                ],
                slices=49,
            )
            self.circle(x, y, 7.195, 8.08, 8.099, 2)
            self.circle(x, y, 7.012, 8.099, 8.114, 5)
        self.circle(32.12, 10.32, 3.49, 5.75, 5.81, 1)
        self.circle(32.12, 10.32, 3.26, 5.81, 5.88, 6)
        self.circle(32.12, 37.59, 3.32, 5.75, 5.82, 7)
        self.circle(37.91, 33.98, 0.575, 5.75, 5.86, 2)
        for side, y, length in [(-1, 55.54, 18.3), (1, 31.14, 6.6), (1, 44.59, 11.6), (1, 58.79, 11.6)]:
            a = bx * (1 + side) - 0.03 * side
            self.shell(
                y,
                0,
                length,
                2.92,
                1.44,
                [
                    (0, a, 2),
                    (-0.03, a + side * 0.18, 2),
                    (-0.18, a + side * 0.50, 1),
                    (-0.29, a + side * 0.57, 11),
                ],
                0,
                8,
            )
        for link in [12.7, 134.75]:
            for side in [-1, 1]:
                k = bx * (1 + side)
                self.shell(link, 0, 1, 6.66, 0.15, [(0, k, 10), (0, k + side * 0.045, 10)], 0, 4)
        self.shell(bx, 0, 9.9, 3.1, 1.55, [(0, 147.4, 2), (0, 147.491, 2)], 1, 12)
        for a in [12.68, 15.04, 17.40, 19.76, 22.12, 24.48, 46.97, 49.33, 51.69, 54.05]:
            self.shell(a, 0, 1.5, 1.5, 0.75, [(0, 147.4, 2), (0, 147.49, 2)], 1, 9)
        return np.vstack(self.data).astype("f4")


class Device:
    def __init__(self, width):
        self.w = width
        self.h = width * 4 // 3
        try:
            self.ctx = gl.create_standalone_context(backend="egl")
        except Exception:
            self.ctx = gl.create_standalone_context()
        c = self.ctx
        self.prog = c.program(vertex_shader=VERTEX, fragment_shader=FRAG)
        self.mesh = c.simple_vertex_array(
            self.prog, c.buffer(Shape().build()), "position", "normal", "mid", "uv"
        )
        self.ms = c.simple_framebuffer((self.w, self.h), components=4, samples=4 if width > 600 else 0)
        self.out = c.simple_framebuffer((self.w, self.h), components=4)
        self.tx = c.texture((390, 844), 4)
        self.tx.use()
        c.enable(gl.DEPTH_TEST)

    def draw(self, t, yaw, pitch, roll, scale, anchor, offset, screen=None):
        if screen is not None:
            self.tx.write(screen)
        self.ms.use()
        self.ms.clear(0, 0, 0, 0)
        pr = self.prog
        pr["rot"].write(matrix(yaw, pitch, roll).T.astype("f4").tobytes())
        pr["dist"].value = 2050 / scale
        pr["focus"].value = 2050
        pr["offset"].value = offset
        pr["anchor"].value = anchor
        pr["time"].value = t
        self.mesh.render()
        self.ctx.copy_framebuffer(self.out, self.ms)
        return np.frombuffer(self.out.read(components=4), dtype="u1").reshape(self.h, self.w, 4)

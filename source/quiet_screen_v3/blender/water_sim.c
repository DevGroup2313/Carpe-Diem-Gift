/* water_sim.c: real falling water and real mist for the Quiet Screen's landscapes (used by land_water.py, which builds it: gcc -O3 -fopenmp).

   drops(): lets drops of water leave a stream's lip and follows each one down: gravity, the air's drag (a heavy clump falls almost freely, fine
   spray soon hangs back: that is what draws a fall's long pale tails), the air's gusts, and the rock: where a drop meets the face it strikes it,
   scatters, runs down it and leaves it again at the next edge. The rock is its relief as the eye sees it (how far each point of it is).
   Everything is laid on the picture as the eye sees it: how much water stands before each point, how long since it left the lip, from where
   across the lip it came, how far off it is, and where it strikes.

   mist(): walks along every line of sight through the air and adds up what the mist there scatters toward the eye, in the light of the lamps
   and of the great light (the sun or the moon), and how much it hides of what stands behind it. The mist's shape is billows within billows
   (a net of noise that tiles), worn away at its edges as real mist is. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define DEG 0.017453292519943295f

static inline uint32_t rnd(uint64_t *s) { *s = *s * 6364136223846793005ULL + 1442695040888963407ULL; uint32_t x = (uint32_t)(((*s >> 18u) ^ *s) >> 27u), r = (uint32_t)(*s >> 59u); return (x >> r) | (x << ((-(int)r) & 31)); }
static inline float uf(uint64_t *s) { return (rnd(s) >> 8) * (1.0f / 16777216.0f); }
static inline float gauss(uint64_t *s) { float a = uf(s) + 1e-7f, b = uf(s); return sqrtf(-2.0f * logf(a)) * cosf(6.2831853f * b); }

/* the picture: w x h points, azimuth az0..az1 (degrees) left to right, elevation el1 (top)..el0 */
typedef struct { int w, h; float az0, az1, el0, el1; } Pic;
/* the relief: nw x nh, azimuth ra0 + i*rs, elevation re0 + j*rs; NaN: nothing */
typedef struct { int w, h; float a0, e0, s; const float *r; } Rel;

static inline float rel_at(const Rel *R, float az, float el, float prefer) {
    float x = (az - R->a0) / R->s, y = (el - R->e0) / R->s;
    if (x < 0 || y < 0 || x > R->w - 2 || y > R->h - 2) return NAN;
    int i = (int)x, j = (int)y; float u = x - i, v = y - j;
    const float *q = R->r + j * R->w + i;
    float a = q[0], b = q[1], c = q[R->w], d = q[R->w + 1];
    float lo = fminf(fminf(a, b), fminf(c, d)), hi = fmaxf(fmaxf(a, b), fmaxf(c, d));
    if (!(hi - lo < 2.5f)) {            /* an edge (or nothing on one side): the corner nearest what is asked for */
        float best = NAN, bd = 1e9f;
        float s[4] = {a, b, c, d};
        for (int k = 0; k < 4; k++) if (isfinite(s[k]) && fabsf(s[k] - prefer) < bd) { bd = fabsf(s[k] - prefer); best = s[k]; }
        return best;
    }
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}

/* the direction the rock's face looks at (az, el), out of the rock */
static void rel_normal(const Rel *R, float cam, float az, float el, float r0, float *n) {
    float e = 0.07f, p[3][3];
    float q[3][2] = {{az, el}, {az + e, el}, {az, el + e}};
    for (int k = 0; k < 3; k++) {
        float r = k ? rel_at(R, q[k][0], q[k][1], r0) : r0;
        if (!isfinite(r) || fabsf(r - r0) > 3.0f) r = r0;
        p[k][0] = r * sinf(q[k][0] * DEG); p[k][1] = r * cosf(q[k][0] * DEG); p[k][2] = cam + r * tanf(q[k][1] * DEG);
    }
    float a[3] = {p[1][0] - p[0][0], p[1][1] - p[0][1], p[1][2] - p[0][2]}, b[3] = {p[2][0] - p[0][0], p[2][1] - p[0][1], p[2][2] - p[0][2]};
    n[0] = a[1] * b[2] - a[2] * b[1]; n[1] = a[2] * b[0] - a[0] * b[2]; n[2] = a[0] * b[1] - a[1] * b[0];
    float l = sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]) + 1e-9f;
    if (n[0] * p[0][0] + n[1] * p[0][1] > 0) l = -l;                 /* toward the eye */
    for (int k = 0; k < 3; k++) n[k] /= l;
}

/* a gust: a slow, smooth sum of sines, its own for each stream */
static inline void gust(float x, float z, float t, float sd, float *gx, float *gy) {
    *gx = 0.55f * sinf(0.21f * z + 0.9f * t + sd) + 0.35f * sinf(0.47f * z - 1.7f * t + 0.31f * x + 2.1f * sd) + 0.22f * sinf(1.1f * z + 2.9f * t + 0.8f * x + 3.7f * sd);
    *gy = 0.5f * sinf(0.26f * z - 0.8f * t + 1.3f * sd) + 0.3f * sinf(0.63f * z + 1.9f * t + 0.5f * x + sd);
}

/* one stream. lip: x, y, z; w: its width; ax, ay: across it, to the right as the eye sees it; ox, oy: the way it leaves; v0; foot: where it ends (m up)
   edge: at ne places across the lip (span times its width in all): how high the rock's rim stands there, and how far back; flow: how much water leaves
   there (NULL: in a few threads of its own)
   n: drops followed; T: the longest time (s); dt; vt0, vt1: the drops' terminal speeds (each drop draws its own between them); gu: the gusts' strength
   out (each w*h, added to): rho (m of water before each point, for a flow of 1 m3/s), age (x rho), u0 (x rho), dist (x rho), hit (blows on the rock)
   feet: up to nf places where drops end: x, y, z, weight (a grid's worth, gathered by the caller) */
void drops(const Pic *P, const Rel *R, float cam, const float *lip, float w, const float *ax, const float *out_, float v0, float foot, int n, float T, float dt,
           float vt0, float vt1, float gu, float near_, float sd, float scat, float bed, const float *edge, int ne, float span, const float *flow, uint64_t seed, const float *full, float *rho, float *age, float *u0m, float *dist, float *hit, float *feet, int nf, float *seen) {
    float kx = P->w / (P->az1 - P->az0), ky = P->h / (P->el1 - P->el0);
    uint64_t S = seed * 7919 + 13;
    float th[7], tw[7];                                              /* the lip's threads: where the rock lets more water through */
    int nt = 3 + (int)(uf(&S) * 3.99f);
    for (int k = 0; k < nt; k++) { th[k] = (k + 0.5f + 0.7f * (uf(&S) - 0.5f)) / nt - 0.5f; tw[k] = 0.35f + uf(&S); }
    float ts = 0; for (int k = 0; k < nt; k++) ts += tw[k];
    float fs = 0; if (flow) for (int k = 0; k < ne; k++) fs += flow[k];
    for (int i = 0; i < n; i++) {
        float q = uf(&S) * (flow ? fs : ts), u; int k = 0;
        if (flow) {                                                  /* over the low places of the rim, as over a weir */
            while (k < ne - 1 && q > flow[k]) { q -= flow[k]; k++; }
            u = ((k + uf(&S) - 0.5f) / (ne - 1) - 0.5f) * span;
            if (u < -0.5f * span) u = -0.5f * span;
            if (u > 0.5f * span) u = 0.5f * span;
        } else {
            while (k < nt - 1 && q > tw[k]) { q -= tw[k]; k++; }
            u = uf(&S) < 0.86f ? th[k] + gauss(&S) * 0.20f / nt * (0.5f + tw[k]) : uf(&S) - 0.5f;
            if (u < -0.5f) u = -0.5f + 0.1f * uf(&S);
            if (u > 0.5f) u = 0.5f - 0.1f * uf(&S);
        }
        /* the rock's edge at this place of the lip: how high (against its lowest notch), and how far back */
        float fe = (u / span + 0.5f) * (ne - 1); int ie = (int)fe; if (ie > ne - 2) ie = ne - 2; fe -= ie;
        float ez = edge[2 * ie] * (1 - fe) + edge[2 * ie + 2] * fe, er = edge[2 * ie + 1] * (1 - fe) + edge[2 * ie + 3] * fe;
        float vt = vt0 * powf(vt1 / vt0, uf(&S));
        float p[3] = {lip[0] + ax[0] * u * w + out_[0] * 0.25f * uf(&S), lip[1] + ax[1] * u * w + out_[1] * 0.25f * uf(&S), lip[2] + ez + 0.10f * (uf(&S) - 0.5f)};
        p[0] -= out_[0] * er; p[1] -= out_[1] * er;
        float sp = v0 * (0.75f + 0.5f * uf(&S));
        float v[3] = {out_[0] * sp + ax[0] * 0.25f * gauss(&S), out_[1] * sp + ax[1] * 0.25f * gauss(&S), -0.25f + 0.15f * gauss(&S)};
        float r0 = sqrtf(p[0] * p[0] + p[1] * p[1]);
        float g_ = 9.81f, t = 0, phase = 6.28f * uf(&S), mine = 0.8f + 0.4f * uf(&S);
        while (t < T) {
            float r = sqrtf(p[0] * p[0] + p[1] * p[1]), az = atan2f(p[0], p[1]) / DEG, el = atan2f(p[2] - cam, r) / DEG;
            if (p[2] < foot || el < P->el0) {
                if (nf) { int f = (int)(rnd(&S) % (uint32_t)nf); feet[4 * f] = p[0]; feet[4 * f + 1] = p[1]; feet[4 * f + 2] = p[2]; feet[4 * f + 3] = 1; }
                break;
            }
            /* the rock */
            float rr = rel_at(R, az, el, r); int touch = 0;
            if (isfinite(rr) && rr > near_ && r > rr - 0.22f && r < rr + 7.0f) {
                float nn[3]; rel_normal(R, cam, az, el, rr, nn);
                float vn = v[0] * nn[0] + v[1] * nn[1] + v[2] * nn[2];
                if (vn < 0) {
                    float b = -vn, e = 0.10f + 0.22f * uf(&S);
                    for (int c = 0; c < 3; c++) v[c] += (1 + e) * b * nn[c];
                    float fr = 1.0f - fminf(0.55f, 0.03f + 0.035f * b);
                    for (int c = 0; c < 3; c++) v[c] *= fr;
                    if (b > 1.2f) {                                  /* it strikes, and scatters */
                        float q_ = scat * b; if (q_ > 9.0f * scat) q_ = 9.0f * scat;
                        float s1 = q_ * gauss(&S), s2 = q_ * fabsf(gauss(&S));
                        v[0] += ax[0] * s1 + nn[0] * s2; v[1] += ax[1] * s1 + nn[1] * s2; v[2] += 0.5f * q_ * fabsf(gauss(&S));
                        int ix = (int)((az - P->az0) * kx), iy = (int)((P->el1 - el) * ky);
                        if (ix >= 0 && iy >= 0 && ix < P->w && iy < P->h) hit[iy * P->w + ix] += b * b / n;
                    }
                }
                /* it runs down the face, not into it */
                float ex = -p[0] / r, ey = -p[1] / r, back = r - (rr - 0.22f);
                p[0] += ex * back; p[1] += ey * back;
                if (nn[2] > 0.75f) { v[0] += ex * 5.0f * dt; v[1] += ey * 5.0f * dt; }                 /* a ledge: it runs out to its edge */
                /* and keeps to its bed: what drifts sideways over the rock is soon held */
                float vs = v[0] * ax[0] + v[1] * ax[1], hold = 1.0f - fminf(0.9f, bed * dt);
                v[0] -= ax[0] * vs * (1 - hold); v[1] -= ax[1] * vs * (1 - hold);
                touch = 1;
            }
            /* the air */
            float gx, gy; gust(p[0], p[2], 0.35f * t * mine + phase * 0.15f, sd, &gx, &gy);
            float wx = gu * gx, wy = gu * 0.7f * gy, wz = -2.2f * (vt > 14 ? 1.0f : 0.45f);
            float a = v[0] - wx, b = v[1] - wy, c = v[2] - wz, s = sqrtf(a * a + b * b + c * c), d = g_ * s / (vt * vt);
            float im = 1.0f / (1.0f + d * dt);
            v[0] = wx + a * im; v[1] = wy + b * im; v[2] = wz + c * im - g_ * dt;
            float j = (touch ? 0.6f : 0.40f) * sqrtf(dt) * gu;
            v[0] += j * gauss(&S); v[1] += j * 0.6f * gauss(&S);
            /* lay it on the picture, as a streak of points no farther apart than one point of it */
            float L_ = sqrtf(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) * dt, px = r * DEG / ky; int m = 1 + (int)(L_ / px); if (m > 12) m = 12;
            for (int q2 = 0; q2 < m; q2++) {
                float f = (q2 + uf(&S)) / m * dt, X = p[0] + v[0] * f, Y = p[1] + v[1] * f, Z = p[2] + v[2] * f;
                float rh = sqrtf(X * X + Y * Y), A = atan2f(X, Y) / DEG, E = atan2f(Z - cam, rh) / DEG;
                float fx = (A - P->az0) * kx - 0.5f, fy = (P->el1 - E) * ky - 0.5f;
                int ix = (int)floorf(fx), iy = (int)floorf(fy);
                if (ix < 0 || iy < 0 || ix >= P->w - 1 || iy >= P->h - 1) continue;
                float D = rh / cosf(E * DEG);
                seen[1] += 1;
                if (full && D > full[iy * P->w + ix] + 1.2f) continue;                      /* behind something */
                seen[0] += 1;
                float ua = fx - ix, va = fy - iy, area = (D * DEG / kx) * (D * DEG / ky), m0 = dt / m / n / area;
                for (int c2 = 0; c2 < 4; c2++) {
                    int o = (iy + (c2 >> 1)) * P->w + ix + (c2 & 1);
                    float k2 = m0 * ((c2 & 1) ? ua : 1 - ua) * ((c2 >> 1) ? va : 1 - va);
                    rho[o] += k2; age[o] += k2 * (t + f); u0m[o] += k2 * u; dist[o] += k2 * D;
                }
            }
            for (int c2 = 0; c2 < 3; c2++) p[c2] += v[c2] * dt;
            t += dt;
        }
        (void)r0;
    }
}

/* ---- the mist ---- */
/* noise: N*N*N, tiles, 0..1 (billows), and a finer one (worn edges) in a second array */
static inline float tri(const float *q, int N, float x, float y, float z) {
    x -= floorf(x); y -= floorf(y); z -= floorf(z);
    x *= N; y *= N; z *= N;
    int i = (int)x, j = (int)y, k = (int)z; float u = x - i, v = y - j, w = z - k;
    i &= N - 1; j &= N - 1; k &= N - 1;
    int i1 = (i + 1) & (N - 1), j1 = (j + 1) & (N - 1), k1 = (k + 1) & (N - 1);
#define Q(a, b, c) q[((c) * N + (b)) * N + (a)]
    float a = Q(i, j, k) * (1 - u) + Q(i1, j, k) * u, b = Q(i, j1, k) * (1 - u) + Q(i1, j1, k) * u;
    float c = Q(i, j, k1) * (1 - u) + Q(i1, j, k1) * u, d = Q(i, j1, k1) * (1 - u) + Q(i1, j1, k1) * u;
#undef Q
    return (a * (1 - v) + b * v) * (1 - w) + (c * (1 - v) + d * v) * w;
}

/* a cloud of mist: x, y, z (its foot's middle); rx, ry (how wide, how deep); h (how high); d (how thick, 1/m); k (the size of its billows, m); kind:
   0: thrown up by falling water, thickest at its foot, spreading; 1: a bank that lies along the ground, its top torn; dx, dy, dz: how the wind has moved
   its billows (m); er: how much it is worn */
typedef struct { float x, y, z, rx, ry, h, d, k, kind, dx, dy, dz, er, sd; } Puff;
typedef struct { int nx, ny, nz; float x0, y0, z0, s; const float *rgb; } Lit;             /* the lamps' light through the air, on a net */
typedef struct { int nx, ny, nz; const float *x, *y, *z; const float *v; } Air;            /* where the great light reaches */

static inline float puff_at(const Puff *p, const float *N1, const float *N2, int N, float x, float y, float z) {
    float a = (x - p->x) / p->rx, b = (y - p->y) / p->ry, zz = z - p->z;
    float e, r2 = a * a + b * b;
    if (zz < -0.35f * p->h) return 0;
    if (p->kind < 0.5f) {                                            /* thrown up: a low dome that thins upward */
        float up = zz / p->h; if (up < 0) up = -0.6f * up;
        float s = 1.0f + 0.8f * up;                                  /* wider as it rises */
        e = 1.0f - r2 / (s * s) - 0.30f * up; e = e < 0 ? 0 : e;
        e *= expf(-1.9f * up);
    } else {                                                         /* a bank */
        float up = zz / p->h; if (up < 0) up = -1.6f * up;
        e = 1.0f - r2; e = e < 0 ? 0 : e; e = e < 0.6f ? e / 0.6f : 1.0f;
        e *= up < 1 ? (1 - up * up * (0.55f + 0.45f * up)) : 0;
    }
    if (e <= 0.0f) return 0;
    float k = 1.0f / p->k, X = (x - p->dx) * k + p->sd, Y = (y - p->dy) * k + 1.7f * p->sd, Z = (z - p->dz) * k * 1.25f;
    /* the billows are carried by a slower, larger swirl */
    float wx = tri(N1, N, X * 0.31f + 0.37f, Y * 0.31f, Z * 0.31f + 0.11f) - 0.5f, wy = tri(N1, N, X * 0.31f + 0.81f, Y * 0.31f + 0.43f, Z * 0.31f) - 0.5f;
    X += 0.55f * wx; Y += 0.55f * wy; Z += 0.35f * (wx + wy);
    float n = tri(N1, N, X, Y, Z), f = tri(N2, N, X * 2.03f + 0.3f, Y * 2.03f, Z * 2.03f);
    float t = n * 0.72f + f * 0.28f;
    float d = e - p->er * (1.0f - t) * (1.15f - 0.55f * e);          /* worn from the outside in */
    if (d <= 0) return 0;
    return p->d * d * (0.55f + 0.9f * t);
}

static inline void lit_at(const Lit *G, float x, float y, float z, float *c) {
    float a = (x - G->x0) / G->s, b = (y - G->y0) / G->s, d = (z - G->z0) / G->s;
    c[0] = c[1] = c[2] = 0;
    if (a < 0 || b < 0 || a > G->nx - 1.01f || b > G->ny - 1.01f || d > G->nz - 1.01f) return;
    if (d < 0) d = 0;
    int i = (int)a, j = (int)b, k = (int)d; float u = a - i, v = b - j, w = d - k;
    for (int m = 0; m < 8; m++) {
        float q = ((m & 1) ? u : 1 - u) * ((m & 2) ? v : 1 - v) * ((m & 4) ? w : 1 - w);
        const float *s = G->rgb + 3 * (((k + (m >> 2)) * G->ny + j + ((m >> 1) & 1)) * G->nx + i + (m & 1));
        c[0] += q * s[0]; c[1] += q * s[1]; c[2] += q * s[2];
    }
}

static inline int cell(const float *a, int n, float x, float *u) {
    if (x <= a[0]) { *u = 0; return 0; }
    if (x >= a[n - 1]) { *u = 1; return n - 2; }
    int lo = 0, hi = n - 1;
    while (hi - lo > 1) { int m = (lo + hi) >> 1; if (a[m] <= x) lo = m; else hi = m; }
    *u = (x - a[lo]) / (a[hi] - a[lo]); return lo;
}

static inline float air_at(const Air *A, float x, float y, float z) {
    float u, v, w; int i = cell(A->x, A->nx, x, &u), j = cell(A->y, A->ny, y, &v), k = cell(A->z, A->nz, z, &w);
    float r = 0;
    for (int m = 0; m < 8; m++) r += ((m & 1) ? u : 1 - u) * ((m & 2) ? v : 1 - v) * ((m & 4) ? w : 1 - w) * A->v[((k + (m >> 2)) * A->ny + j + ((m >> 1) & 1)) * A->nx + i + (m & 1)];
    return r;
}

/* the picture's mist. dist: how far each point stands (m); great[3], sky[3]: what a unit of mist scatters of the great light and of the sky;
   out: g (rgb, by the great light and the sky), l (rgb, by the lamps), t (what still shows of what stands behind), each w*h */
void mist(const Pic *P, float cam, const float *dist, const Puff *pf, int np, const float *N1, const float *N2, int N, const Lit *G, const Air *A,
          const float *great, const float *sky, float far_, float step, float *g, float *l, float *t) {
#pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < P->h; y++) {
        uint64_t S = 77 + y * 9176;
        float el = P->el1 - (y + 0.5f) * (P->el1 - P->el0) / P->h, ce = cosf(el * DEG), se = sinf(el * DEG);
        for (int x = 0; x < P->w; x++) {
            float az = P->az0 + (x + 0.5f) * (P->az1 - P->az0) / P->w, d[3] = {sinf(az * DEG) * ce, cosf(az * DEG) * ce, se};
            float D = dist[y * P->w + x]; if (D > far_) D = far_;
            /* which clouds this line meets, and where */
            int on[96], no = 0; float a0[96], a1[96], lo = 1e9f, hi = 0;
            for (int k = 0; k < np && no < 96; k++) {
                const Puff *p = pf + k;
                float R = fmaxf(p->rx, p->ry) * (p->kind < 0.5f ? 1.9f : 1.05f), H = p->h * (p->kind < 0.5f ? 1.9f : 1.05f);
                float cz = p->z + 0.35f * H;
                /* a sphere stretched to R, R, H round (x, y, cz) */
                float ox = -p->x / R, oy = -p->y / R, oz = (cam - cz) / H, dx = d[0] / R, dy = d[1] / R, dz = d[2] / H;
                float a = dx * dx + dy * dy + dz * dz, b = ox * dx + oy * dy + oz * dz, c = ox * ox + oy * oy + oz * oz - 1.0f, q = b * b - a * c;
                if (q <= 0) continue;
                q = sqrtf(q); float s0 = (-b - q) / a, s1 = (-b + q) / a;
                if (s0 < 1.0f) s0 = 1.0f;
                if (s1 > D) s1 = D;
                if (s1 <= s0) continue;
                on[no] = k; a0[no] = s0; a1[no] = s1; no++;
                if (s0 < lo) lo = s0;
                if (s1 > hi) hi = s1;
            }
            float T = 1, c1[3] = {0, 0, 0}, c2[3] = {0, 0, 0};
            if (no) {
                float s = lo, jit = uf(&S);
                while (s < hi && T > 0.01f) {
                    float ds = step * (0.35f + s / 420.0f);
                    /* over the empty parts of the way */
                    int in = 0; float nx = hi;
                    for (int k = 0; k < no; k++) { if (s < a1[k] && s + ds > a0[k]) in = 1; else if (a0[k] >= s + ds && a0[k] < nx) nx = a0[k]; }
                    if (!in) { s = nx; continue; }
                    float m = s + ds * jit; if (m > D) break;
                    float X = d[0] * m, Y = d[1] * m, Z = cam + d[2] * m, q = 0;
                    float lv = cam - 0.0130907f * m;                     /* the lake, as the screen draws it: from 0.75 degrees under the horizon */
                    if (Z > lv) for (int k = 0; k < no; k++) if (m > a0[k] && m < a1[k]) q += puff_at(pf + on[k], N1, N2, N, X, Y, Z);
                    if (q > 1e-6f) {
                        /* just over the water it thins, here more, there less, so that it does not end in a straight line */
                        float low = (Z - lv) / (0.4f + 2.8f * tri(N1, N, X * 0.045f + 0.2f, Y * 0.045f, 0.4f)); if (low < 1) q *= low * low * (3 - 2 * low);
                        float seg = ds; if (s + ds > D) seg = D - s;
                        float o = 1.0f - expf(-q * seg), lm[3]; lit_at(G, X, Y, Z, lm);
                        float w = air_at(A, X, Y, Z);
                        for (int c = 0; c < 3; c++) { c1[c] += T * o * (great[c] * w + sky[c]); c2[c] += T * o * lm[c]; }
                        T *= 1.0f - o;
                    }
                    s += ds;
                }
            }
            int o = y * P->w + x;
            for (int c = 0; c < 3; c++) { g[3 * o + c] = c1[c]; l[3 * o + c] = c2[c]; }
            t[o] = T;
        }
    }
}

/* the lamps' light on a net through the air. lamps: x, y, z, watts, r, g, b (each); soft: a lamp is never nearer than this (m) */
void lamps_net(const float *la, int n, Lit *G, float *rgb, float soft, float reach) {
#pragma omp parallel for schedule(dynamic)
    for (int k = 0; k < G->nz; k++) for (int j = 0; j < G->ny; j++) for (int i = 0; i < G->nx; i++) {
        float x = G->x0 + i * G->s, y = G->y0 + j * G->s, z = G->z0 + k * G->s, c[3] = {0, 0, 0};
        for (int q = 0; q < n; q++) {
            const float *p = la + 7 * q; float a = x - p[0], b = y - p[1], d = z - p[2], r2 = a * a + b * b + d * d;
            if (r2 > reach * reach) continue;
            float w = p[3] / (39.478f * (r2 + soft * soft)), f = 1.0f - r2 / (reach * reach); w *= f * f;
            c[0] += w * p[4]; c[1] += w * p[5]; c[2] += w * p[6];
        }
        float *o = rgb + 3 * ((k * G->ny + j) * G->nx + i); o[0] = c[0]; o[1] = c[1]; o[2] = c[2];
    }
}

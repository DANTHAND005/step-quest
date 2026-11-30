import 'dart:math' as math;

import 'package:flutter/material.dart';

const runSlot = 84.0;

const _s = 1.1;
const _hang = 30 * _s;
const _slotFeet = 4 + 24 + runSlot;
const _drop = 130.0;
const _idle = 500.0;
const _air = 700.0;
const _landAt = _idle + _air;
const _accel = 500.0;
const _vmax = 0.3;
const _stride = 100.0;
const _tan = Color(0xFFC89B5E);
const _dark = Color(0xFF5B3A1A);

class _Run {
  _Run(this.w, this.cardW);

  final double w;
  final double cardW;

  late final x0 = w * 0.2;
  late final len = math.min(250.0, math.max(110.0, w * 0.2));
  late final reach = math.sqrt(len * len - _hang * _hang);
  late final coast = cardW * 0.3;
  late final land = x0 + cardW / 2 + 60;
  late final snap =
      _landAt + _timeFor(math.max(1, w / 2 - coast + cardW / 2 + reach - land));
  late final stop = snap + 3 * coast / _vmax;
  late final total =
      [stop, snap + 2300, _landAt + _timeFor(w + 80 - land)].reduce(math.max);

  static double ran(double t) =>
      _vmax * (t < _accel ? t * t / (2 * _accel) : _accel / 2 + t - _accel);

  static double _timeFor(double d) {
    final a = _vmax * _accel / 2;
    return d < a ? math.sqrt(2 * _accel * d / _vmax) : _accel + (d - a) / _vmax;
  }

  double figureX(double ms) => ms < _idle
      ? x0
      : ms < _landAt
          ? x0 + (land - x0) * (ms - _idle) / _air
          : land + ran(ms - _landAt);

  double cardCenter(double ms) {
    if (ms < snap) return math.max(x0, figureX(ms) - reach - cardW / 2);
    final t = ((ms - snap) / (stop - snap)).clamp(0.0, 1.0);
    return w / 2 - coast * (1 - Curves.easeOutCubic.transform(t));
  }
}

class RunIntro extends StatelessWidget {
  const RunIntro({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    final reduced = MediaQuery.disableAnimationsOf(context);
    final green = Theme.of(context).colorScheme.primary;
    return LayoutBuilder(builder: (context, box) {
      final run = _Run(box.maxWidth, math.min(400, box.maxWidth - 32));
      final card = SizedBox(width: run.cardW, child: child);
      if (reduced) return Center(child: card);
      return TweenAnimationBuilder<double>(
        tween: Tween(begin: 0, end: run.total),
        duration: Duration(milliseconds: run.total.round()),
        child: card,
        builder: (context, ms, card) => Transform.translate(
          offset: Offset(run.cardCenter(ms) - run.w / 2, 0),
          child: Center(
            child: CustomPaint(
              painter: _Painter(run, ms, green, front: false),
              foregroundPainter: _Painter(run, ms, green, front: true),
              child: card,
            ),
          ),
        ),
      );
    });
  }
}

class _Painter extends CustomPainter {
  _Painter(this.run, this.ms, this.color, {required this.front});

  final _Run run;
  final double ms;
  final Color color;
  final bool front;

  static Offset _limb(Offset from, double angle, double len) =>
      from + Offset(math.sin(angle), math.cos(angle)) * len;

  static void _rope(Canvas c, Offset a, Offset b, double len, double alpha,
      {double width = 7, double strain = 0}) {
    final d = b - a;
    final chord = d.distance;
    final slack = math.max(0.0, len - chord);
    final sag = math.min(2 * math.sqrt(3 * chord * slack / 8), 2 * (_hang - 4));
    var n = chord == 0 ? Offset.zero : Offset(-d.dy, d.dx) / chord;
    if (n.dy < 0) n = -n;
    final mid = (a + b) / 2 + n * sag;
    final path = Path()
      ..moveTo(a.dx, a.dy)
      ..quadraticBezierTo(mid.dx, mid.dy, b.dx, b.dy);
    final p = Paint()
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;
    final fill = Color.lerp(_tan, const Color(0xFFF3E3C3), strain)!;
    c.drawPath(
        path,
        p
          ..color = _dark.withValues(alpha: alpha)
          ..strokeWidth = width + 2.5);
    c.drawPath(
        path,
        p
          ..color = fill.withValues(alpha: alpha)
          ..strokeWidth = width);
    p
      ..color = _dark.withValues(alpha: alpha * 0.7)
      ..strokeWidth = 1.6;
    for (final m in path.computeMetrics()) {
      for (var s = 3.0; s < m.length; s += 6.5) {
        final t = m.getTangentForOffset(s)!;
        final across = Offset(-t.vector.dy, t.vector.dx) * (width / 2);
        c.drawLine(t.position - across - t.vector * 1.5,
            t.position + across + t.vector * 1.5, p);
      }
    }
  }

  @override
  void paint(Canvas canvas, Size size) {
    final ox = -(run.cardCenter(ms) - run.cardW / 2);
    Offset at(double x, double y) => Offset(x + ox, y);
    final ground = _slotFeet + _drop;
    final x = run.figureX(ms);
    final u = ((ms - _idle) / _air).clamp(0.0, 1.0);
    final running = ms >= _landAt;
    final inAir = ms >= _idle && !running;
    final phase = running
        ? (x - run.land) / _stride * 2 * math.pi
        : (inAir ? math.pi / 2 : 0.0);
    final bob = running ? 3 * math.sin(phase).abs() : 0.0;
    final feetY = ms < _idle
        ? _slotFeet
        : inAir
            ? _slotFeet + _drop * u * u - 200 * u * (1 - u)
            : ground;
    final feet = at(x, feetY - bob);
    final hip = feet + const Offset(0, -_hang);

    if (!front) {
      _paintRope(canvas, at, hip, ground);
      return;
    }

    final lean = running ? 0.25 : (inAir ? 0.35 : 0.05);
    final up = Offset(math.sin(lean), -math.cos(lean));
    final shoulder = hip + up * 24 * _s;
    final line = Paint()
      ..color = color
      ..strokeWidth = 4.5
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round
      ..style = PaintingStyle.stroke;
    final path = Path()
      ..moveTo(hip.dx, hip.dy)
      ..lineTo(shoulder.dx, shoulder.dy);
    for (final side in [1.0, -1.0]) {
      final leg = side * math.sin(phase) * 0.8;
      final knee = _limb(hip, leg, 15 * _s);
      final foot = _limb(knee, leg - 0.6, 15 * _s);
      final arm = -side * math.sin(phase) * 0.9;
      final elbow = _limb(shoulder, arm, 11 * _s);
      final hand = _limb(elbow, arm + 1.0, 11 * _s);
      path
        ..moveTo(hip.dx, hip.dy)
        ..lineTo(knee.dx, knee.dy)
        ..lineTo(foot.dx, foot.dy)
        ..moveTo(shoulder.dx, shoulder.dy)
        ..lineTo(elbow.dx, elbow.dy)
        ..lineTo(hand.dx, hand.dy);
    }
    canvas.drawPath(path, line);
    canvas.drawCircle(shoulder + up * 11 * _s, 8 * _s, line);

    canvas.drawCircle(hip, 5.5, Paint()..color = _tan);
    canvas.drawCircle(
        hip,
        5.5,
        Paint()
          ..color = _dark
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.5);
  }

  void _paintRope(Canvas canvas, Offset Function(double, double) at, Offset hip,
      double ground) {
    final anchor = at(run.cardCenter(ms) + run.cardW / 2, ground - _hang);
    if (ms < run.snap) {
      final strain = ((ms - (run.snap - 300)) / 300).clamp(0.0, 1.0);
      _rope(canvas, anchor, hip, run.len, 1,
          width: 7 - 3 * strain, strain: strain);
      return;
    }
    final t = ms - run.snap;
    final fade = 1 - ((t - 1200) / 1000).clamp(0.0, 1.0);
    final swing = 1 - math.exp(-t / 350) * math.cos(t / 130);
    final whip = 1 - 0.3 * math.sin(t / 60).abs() * math.exp(-t / 300);
    final half = run.len / 2;
    final frayed = Paint()
      ..color = _tan.withValues(alpha: fade)
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round;

    for (final (from, sign, target) in [
      (anchor, 1.0, math.pi / 2),
      (hip, -1.0, 0.9)
    ]) {
      final phi = target * swing;
      final end =
          from + Offset(sign * math.cos(phi), math.sin(phi)) * half * whip;
      _rope(canvas, from, end, half, fade);
      for (final k in [-0.5, 0.0, 0.5]) {
        canvas.drawLine(
            end,
            end + Offset(sign * math.cos(phi + k), math.sin(phi + k)) * 7,
            frayed);
      }
    }

    if (t < 600) {
      final bx =
          (run.cardCenter(run.snap) + run.cardW / 2 + run.figureX(run.snap)) /
              2;
      final fiber = Paint()
        ..color = _tan.withValues(alpha: 1 - t / 600)
        ..strokeWidth = 2
        ..strokeCap = StrokeCap.round;
      for (var i = 0; i < 10; i++) {
        final a = i * 0.63 - 1.0;
        final v = 0.07 + 0.02 * (i % 4);
        final dir = Offset(math.cos(a), math.sin(a));
        final pos =
            at(bx, ground - _hang) + dir * v * t + Offset(0, 0.0008 * t * t);
        canvas.drawLine(pos, pos + dir * 6, fiber);
      }
    }
  }

  @override
  bool shouldRepaint(_Painter old) => old.ms != ms;
}

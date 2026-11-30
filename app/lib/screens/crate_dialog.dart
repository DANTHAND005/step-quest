import 'dart:async';
import 'dart:math';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../api.dart';
import '../widgets.dart';

Future<void> showCrateOpening(BuildContext context, Api api,
        {String? product}) =>
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (_) => _CrateOpening(api, product),
    );

const _levels = {
  'common': 1,
  'uncommon': 2,
  'rare': 3,
  'epic': 4,
  'legendary': 5,
  'mythic': 6,
};

class _CrateOpening extends StatefulWidget {
  const _CrateOpening(this.api, this.product);

  final Api api;
  final String? product;

  @override
  State<_CrateOpening> createState() => _CrateOpeningState();
}

class _CrateOpeningState extends State<_CrateOpening> {
  Map<String, dynamic>? _prize;
  bool _glow = false;
  bool _landed = false;

  @override
  void initState() {
    super.initState();
    _open();
  }

  Timer? _glowTimer;
  Timer? _landTimer;

  @override
  void dispose() {
    _glowTimer?.cancel();
    _landTimer?.cancel();
    super.dispose();
  }

  Future<void> _open() async {
    try {
      final prize = await widget.api.buy(widget.product!);
      if (!mounted) return;
      setState(() => _prize = prize);
      _glowTimer = Timer(_glowAt, () => setState(() => _glow = true));
      _landTimer = Timer(_landAt, _onLanded);
    } on ApiError catch (e) {
      if (!mounted) return;
      final messenger = ScaffoldMessenger.of(context);
      Navigator.pop(context);
      messenger.showSnackBar(SnackBar(content: Text(e.message)));
    }
  }

  void _onLanded() {
    HapticFeedback.heavyImpact();
    setState(() => _landed = true);
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final prize = _prize;
    final rarity = prize?['rarity'] as String?;
    final color = rarityColors[rarity];

    return Dialog(
      backgroundColor: Colors.white,
      surfaceTintColor: Colors.transparent,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(28)),
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            SizedBox(
              height: _stage,
              width: _stage,
              child: Stack(
                alignment: Alignment.center,
                children: [
                  AnimatedOpacity(
                    opacity: _glow && !_landed ? 1 : 0,
                    duration: const Duration(milliseconds: 600),
                    child: Container(
                      width: _stage,
                      height: _stage,
                      decoration: const BoxDecoration(
                        shape: BoxShape.circle,
                        gradient: RadialGradient(colors: [
                          Color(0xCCFFC107),
                          Color(0x00FFC107),
                        ]),
                      ),
                    ),
                  ),
                  if (prize != null && _landed)
                    _Burst(
                      item: prize['item'] as String,
                      color: color!,
                      level: _levels[rarity] ?? 1,
                    ),
                  if (prize != null)
                    Model3D(
                        'assets/models/hatch_${prize['item']}_${widget.product == 'gold' ? 'gold' : 'wood'}.glb'),
                ],
              ),
            ),
            const SizedBox(height: 8),
            if (!_landed)
              Text('Opening...', style: text.titleMedium)
            else
              FadeSlideIn(
                child: Column(
                  children: [
                    Text(
                      _title(prize!['item'] as String),
                      style: text.headlineSmall
                          ?.copyWith(fontWeight: FontWeight.bold),
                    ),
                    Text(
                      rarity!.toUpperCase(),
                      style: text.titleMedium
                          ?.copyWith(color: color, fontWeight: FontWeight.bold),
                    ),
                    Text('+${prize['bonus']} bonus coins',
                        style: text.bodyLarge),
                    const SizedBox(height: 16),
                    FilledButton(
                        onPressed: () => Navigator.pop(context),
                        child: const Text('Nice!')),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }
}

const _stage = 300.0;
const _landing = Offset(_stage / 2, _stage * 0.62);
const _glowAt = Duration(milliseconds: 1500);
const _landAt = Duration(milliseconds: 4300);

String _title(String item) => item[0].toUpperCase() + item.substring(1);

class _Spark {
  _Spark(Random r)
      : angle = r.nextDouble() * 2 * pi,
        speed = 0.45 + r.nextDouble() * 0.55,
        size = 3 + r.nextDouble() * 5,
        pick = r.nextInt(3);

  final double angle;
  final double speed;
  final double size;
  final int pick;
}

class _Burst extends StatefulWidget {
  const _Burst({required this.item, required this.color, required this.level});

  final String item;
  final Color color;
  final int level;

  @override
  State<_Burst> createState() => _BurstState();
}

class _BurstState extends State<_Burst> with TickerProviderStateMixin {
  late final AnimationController _burst = AnimationController(
      vsync: this, duration: const Duration(milliseconds: 1600))
    ..forward();
  late final AnimationController _idle =
      AnimationController(vsync: this, duration: const Duration(seconds: 8))
        ..repeat();
  late final List<_Spark> _sparks = () {
    final r = Random(widget.item.hashCode);
    return [for (var i = 0; i < 14 + widget.level * 8; i++) _Spark(r)];
  }();

  @override
  void dispose() {
    _burst.dispose();
    _idle.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: Listenable.merge([_burst, _idle]),
      builder: (context, _) {
        final t = _burst.value;
        final center = _landing - const Offset(_stage / 2, _stage / 2);
        return SizedBox(
          width: _stage,
          height: _stage,
          child: Stack(
            children: [
              Positioned.fill(
                child: Transform.translate(
                  offset: center,
                  child: CustomPaint(
                    painter: _RaysPainter(
                      turn: _idle.value * 2 * pi,
                      color: widget.color,
                      opacity: Curves.easeOut.transform(min(1, t * 2)),
                      strong: widget.level >= 3,
                    ),
                  ),
                ),
              ),
              Positioned.fill(
                child: Transform.translate(
                  offset: center,
                  child: CustomPaint(
                    painter: _SparkPainter(
                      sparks: _sparks,
                      progress: Curves.easeOutCubic.transform(t),
                      color: widget.color,
                    ),
                  ),
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}

class _RaysPainter extends CustomPainter {
  _RaysPainter({
    required this.turn,
    required this.color,
    required this.opacity,
    required this.strong,
  });

  final double turn;
  final Color color;
  final double opacity;
  final bool strong;

  @override
  void paint(Canvas canvas, Size size) {
    final center = size.center(Offset.zero);
    final radius = size.width / 2;
    final rect = Rect.fromCircle(center: center, radius: radius);
    final paint = Paint()
      ..shader = RadialGradient(colors: [
        color.withValues(alpha: (strong ? 0.7 : 0.45) * opacity),
        color.withValues(alpha: 0),
      ]).createShader(rect);
    const rays = 12;
    for (var i = 0; i < rays; i++) {
      final a = turn + i * 2 * pi / rays;
      final path = Path()
        ..moveTo(center.dx, center.dy)
        ..arcTo(rect, a, pi / rays, false)
        ..close();
      canvas.drawPath(path, paint);
    }
  }

  @override
  bool shouldRepaint(_RaysPainter old) => true;
}

class _SparkPainter extends CustomPainter {
  _SparkPainter(
      {required this.sparks, required this.progress, required this.color});

  final List<_Spark> sparks;
  final double progress;
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final center = size.center(Offset.zero);
    final colors = [color, Colors.white, const Color(0xFFFFD54F)];
    canvas.drawCircle(
      center,
      size.width * 0.5 * progress,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 8 * (1 - progress)
        ..color = color.withValues(alpha: (1 - progress).clamp(0.0, 1.0)),
    );
    for (final s in sparks) {
      final d = s.speed * size.width * 0.5 * progress;
      final pos = center + Offset(cos(s.angle), sin(s.angle)) * d;
      final fade = (1 - progress).clamp(0.0, 1.0);
      canvas.drawCircle(
        pos,
        s.size * (1 - progress * 0.5),
        Paint()..color = colors[s.pick].withValues(alpha: fade),
      );
    }
  }

  @override
  bool shouldRepaint(_SparkPainter old) => true;
}

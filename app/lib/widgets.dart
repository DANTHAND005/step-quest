import 'dart:async';

import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:model_viewer_plus/model_viewer_plus.dart';

import 'api.dart';

String formatNumber(int n) {
  final digits = n.toString();
  final out = StringBuffer();
  for (var i = 0; i < digits.length; i++) {
    if (i > 0 && (digits.length - i) % 3 == 0) out.write(',');
    out.write(digits[i]);
  }
  return out.toString();
}

const rarityColors = {
  'common': Color(0xFF9E9E9E),
  'uncommon': Color(0xFF43A047),
  'rare': Color(0xFF1E88E5),
  'epic': Color(0xFF8E24AA),
  'legendary': Color(0xFFFFB300),
  'mythic': Color(0xFFE91E63),
};

class Avatar extends StatelessWidget {
  const Avatar(this.name, {super.key, this.item, this.radius = 20});

  final String name;
  final String? item;
  final double radius;

  @override
  Widget build(BuildContext context) {
    final image = item == null ? null : 'assets/characters/$item.png';
    final letter = name.isEmpty ? '?' : name[0].toUpperCase();
    return CircleAvatar(
      radius: radius,
      child: AnimatedSwitcher(
        duration: const Duration(milliseconds: 350),
        transitionBuilder: (child, anim) =>
            ScaleTransition(scale: anim, child: child),
        child: image == null
            ? Text(letter,
                key: ValueKey(letter), style: TextStyle(fontSize: radius * 0.9))
            : Image.asset(image,
                key: ValueKey(image),
                width: radius * 1.7,
                height: radius * 1.7),
      ),
    );
  }
}

class Model3D extends StatelessWidget {
  const Model3D(this.asset, {super.key});

  final String asset;

  @override
  Widget build(BuildContext context) {
    return ModelViewer(
      key: ValueKey(asset),
      src: kIsWeb ? 'assets/$asset' : asset,
      autoPlay: true,
      ar: false,
      cameraControls: false,
      disableZoom: true,
      disablePan: true,
      disableTap: true,
      interactionPrompt: InteractionPrompt.none,
      backgroundColor: Colors.transparent,
    );
  }
}

class StatCard extends StatelessWidget {
  const StatCard({
    super.key,
    required this.color,
    required this.icon,
    required this.label,
    this.value,
    this.text,
  });

  final Color color;
  final IconData icon;
  final String label;

  final int? value;
  final String? text;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context).textTheme;
    final big = theme.headlineSmall?.copyWith(fontWeight: FontWeight.bold);
    return Card(
      color: color,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, color: Theme.of(context).colorScheme.onSurface),
            const SizedBox(height: 8),
            value != null
                ? CountUp(value!, style: big)
                : Text(text ?? '', style: big),
            Text(label, style: theme.bodyMedium),
          ],
        ),
      ),
    );
  }
}

class CountUp extends StatelessWidget {
  const CountUp(this.value, {super.key, this.style, this.suffix = ''});

  final int value;
  final TextStyle? style;
  final String suffix;

  @override
  Widget build(BuildContext context) {
    return TweenAnimationBuilder<int>(
      tween: IntTween(begin: 0, end: value),
      duration: const Duration(milliseconds: 900),
      curve: Curves.easeOutCubic,
      builder: (_, v, __) => Text('${formatNumber(v)}$suffix', style: style),
    );
  }
}

class FadeSlideIn extends StatelessWidget {
  const FadeSlideIn({super.key, this.index = 0, required this.child});

  final int index;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0, end: 1),
      duration: Duration(milliseconds: 350 + 80 * index.clamp(0, 8)),
      curve: Curves.easeOutCubic,
      child: child,
      builder: (_, t, child) => Opacity(
        opacity: t,
        child:
            Transform.translate(offset: Offset(0, 24 * (1 - t)), child: child),
      ),
    );
  }
}

class Wiggle extends StatefulWidget {
  const Wiggle({
    super.key,
    required this.child,
    this.turns = 0.03,
    this.period = const Duration(milliseconds: 700),
  });

  final Widget child;
  final double turns;
  final Duration period;

  @override
  State<Wiggle> createState() => _WiggleState();
}

class _WiggleState extends State<Wiggle> with SingleTickerProviderStateMixin {
  late final _c = AnimationController(vsync: this, duration: widget.period)
    ..repeat(reverse: true);

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return RotationTransition(
      turns: Tween(begin: -widget.turns, end: widget.turns)
          .animate(CurvedAnimation(parent: _c, curve: Curves.easeInOut)),
      child: widget.child,
    );
  }
}

class LoadView<T> extends StatefulWidget {
  const LoadView(
      {super.key, required this.load, required this.builder, this.autoRefresh});

  final Future<T> Function() load;

  final Duration? autoRefresh;

  final Widget Function(
      BuildContext context, T data, Future<void> Function() reload) builder;

  @override
  State<LoadView<T>> createState() => _LoadViewState<T>();
}

class _LoadViewState<T> extends State<LoadView<T>> {
  T? _data;
  Object? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _reload();
    final every = widget.autoRefresh;
    if (every != null) {
      _timer = Timer.periodic(every, (_) => _reload(quiet: true));
    }
  }

  Timer? _timer;

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _reload({bool quiet = false}) async {
    try {
      final data = await widget.load();
      if (!mounted) return;
      setState(() {
        _data = data;
        _error = null;
        _loading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _error = e;
        _loading = false;
      });

      if (_data != null && !quiet) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text('$e')));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());

    if (_data == null) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text('$_error', textAlign: TextAlign.center),
              const SizedBox(height: 16),
              FilledButton(
                onPressed: () {
                  setState(() => _loading = true);
                  _reload();
                },
                child: const Text('Try again'),
              ),
            ],
          ),
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: _reload,
      child: widget.builder(context, _data as T, _reload),
    );
  }
}

Future<bool> tryApi(
    BuildContext context, Future<void> Function() action) async {
  try {
    await action();
    return true;
  } on ApiError catch (e) {
    if (context.mounted) {
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(e.message)));
    }
    return false;
  }
}

class AnimatedBar extends StatelessWidget {
  const AnimatedBar(
      {super.key,
      required this.value,
      required this.ms,
      required this.height,
      this.color,
      this.background});
  final double value;
  final int ms;
  final double height;
  final Color? color, background;

  @override
  Widget build(BuildContext context) => TweenAnimationBuilder<double>(
        tween: Tween(begin: 0, end: value),
        duration: Duration(milliseconds: ms),
        curve: Curves.easeOutCubic,
        builder: (_, v, __) => ClipRRect(
          borderRadius: BorderRadius.circular(8),
          child: LinearProgressIndicator(
            value: v,
            minHeight: height,
            color: color,
            backgroundColor: background ?? color?.withValues(alpha: 0.15),
          ),
        ),
      );
}

class StatPair extends StatelessWidget {
  const StatPair(this.left, this.right, {super.key});

  final Widget left;
  final Widget right;

  @override
  Widget build(BuildContext context) => Row(
        children: [
          Expanded(child: left),
          const SizedBox(width: 8),
          Expanded(child: right),
        ],
      );
}

class Owned extends StatelessWidget {
  const Owned(this.asset, {super.key, required this.owned, required this.size});

  final String asset;
  final bool owned;
  final double size;

  @override
  Widget build(BuildContext context) => Opacity(
        opacity: owned ? 1 : 0.4,
        child: ColorFiltered(
          colorFilter: ColorFilter.mode(
              owned ? Colors.transparent : const Color(0xFF6B5B45),
              owned ? BlendMode.dst : BlendMode.srcATop),
          child: Image.asset(asset, width: size, height: size),
        ),
      );
}

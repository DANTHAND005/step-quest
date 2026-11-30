import 'dart:math';

import 'package:flutter/material.dart';

import '../api.dart';
import '../widgets.dart';

final _months = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');

String _pretty(String iso) {
  final d = DateTime.parse(iso);
  return '${_months[d.month - 1]} ${d.day}';
}

class StatsScreen extends StatefulWidget {
  const StatsScreen({super.key, required this.api});

  final Api api;

  @override
  State<StatsScreen> createState() => _StatsScreenState();
}

class _StatsScreenState extends State<StatsScreen> {
  int _range = 7;

  Future<Map<String, dynamic>> _load() async {
    final all = await Future.wait<Object>([
      widget.api.history(),
      widget.api.progress(),
      widget.api.leaderboard('week'),
    ]);
    return {
      ...(all[0] as Map<String, dynamic>),
      'progress': all[1],
      'board': all[2]
    };
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Your stats')),
      body: LoadView<Map<String, dynamic>>(
        load: _load,
        builder: (context, d, _) {
          final text = Theme.of(context).textTheme;
          final colors = Theme.of(context).colorScheme;
          final progress = d['progress'] as Map<String, dynamic>;
          final all = d['days'] as List<dynamic>;
          final shown = all.sublist(all.length - _range);
          final sum = shown.fold<int>(0, (a, day) => a + (day['steps'] as int));
          final best = d['best_day'] as Map<String, dynamic>;
          final thisWeek = d['this_week'] as int;
          final lastWeek = d['last_week'] as int;
          final up = thisWeek >= lastWeek;

          return ListView(
            physics: const AlwaysScrollableScrollPhysics(),
            padding: const EdgeInsets.all(16),
            children: [
              SegmentedButton<int>(
                segments: const [
                  ButtonSegment(value: 7, label: Text('7 days')),
                  ButtonSegment(value: 30, label: Text('30 days')),
                ],
                selected: {_range},
                onSelectionChanged: (s) => setState(() => _range = s.first),
              ),
              const SizedBox(height: 12),
              FadeSlideIn(
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text('Steps per day', style: text.titleMedium),
                        Text(
                          '${formatNumber(sum)} total, ${formatNumber(sum ~/ _range)} a day',
                          style: text.bodyMedium,
                        ),
                        const SizedBox(height: 16),
                        _Bars(
                            key: ValueKey(_range),
                            days: shown,
                            goal: progress['goal'] as int),
                        const SizedBox(height: 8),
                        Text(
                          'The line is your goal of ${formatNumber(progress['goal'] as int)}',
                          style: text.bodySmall,
                        ),
                      ],
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 8),
              FadeSlideIn(
                index: 1,
                child: StatPair(
                    StatCard(
                      color: colors.tertiaryContainer,
                      icon: Icons.emoji_events_outlined,
                      label: best['date'] == null
                          ? 'Best day'
                          : 'Best day, ${_pretty(best['date'] as String)}',
                      value: best['steps'] as int,
                    ),
                    StatCard(
                      color: colors.secondaryContainer,
                      icon: Icons.date_range_outlined,
                      label: 'Best week',
                      value: d['best_week'] as int,
                    )),
              ),
              const SizedBox(height: 8),
              FadeSlideIn(
                index: 2,
                child: StatPair(
                    StatCard(
                      color: colors.primaryContainer,
                      icon: Icons.local_fire_department_outlined,
                      label: 'Longest streak',
                      text: '${progress['best_streak']} days',
                    ),
                    StatCard(
                      color: colors.primaryContainer,
                      icon: Icons.speed_outlined,
                      label: 'Daily average',
                      value: d['average'] as int,
                    )),
              ),
              const SizedBox(height: 8),
              FadeSlideIn(
                index: 3,
                child: Card(
                  child: ListTile(
                    leading: Icon(up ? Icons.trending_up : Icons.trending_down,
                        size: 32),
                    title: Text('${formatNumber(thisWeek)} steps this week'),
                    subtitle: Text(
                      lastWeek == 0
                          ? 'No steps the week before to compare with'
                          : '${up ? 'Up' : 'Down'} ${((thisWeek - lastWeek).abs() * 100 / lastWeek).round()}% '
                              'from ${formatNumber(lastWeek)} the week before',
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 8),
              FadeSlideIn(
                  index: 4,
                  child: _VersusFriends(
                      d['board'] as List<dynamic>, widget.api.username)),
            ],
          );
        },
      ),
    );
  }
}

class _Bars extends StatelessWidget {
  const _Bars({super.key, required this.days, required this.goal});

  final List<dynamic> days;
  final int goal;

  static const _height = 140.0;
  static const _labelHeight = 22.0;

  String _label(int i, String date) {
    final day = DateTime.parse(date);
    if (days.length <= 7) return 'MTWTFSS'[day.weekday - 1];
    return i % 5 == 0 || i == days.length - 1 ? '${day.day}' : '';
  }

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final text = Theme.of(context).textTheme;
    final peak =
        days.fold<int>(goal, (m, d) => max(m, d['steps'] as int)) * 1.1;
    final gap = days.length > 10 ? 1.0 : 4.0;

    return SizedBox(
      height: _height + _labelHeight,
      child: Stack(
        children: [
          Positioned(
            left: 0,
            right: 0,
            bottom: _labelHeight + _height * goal / peak,
            child: Container(
                height: 2, color: colors.primary.withValues(alpha: 0.35)),
          ),
          Row(
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              for (final (i, d) in days.indexed)
                Expanded(
                  child: Tooltip(
                    message:
                        '${_pretty(d['date'] as String)}: ${formatNumber(d['steps'] as int)} steps',
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.end,
                      children: [
                        TweenAnimationBuilder<double>(
                          tween:
                              Tween(begin: 0, end: (d['steps'] as int) / peak),
                          duration: Duration(milliseconds: 500 + 15 * i),
                          curve: Curves.easeOutCubic,
                          builder: (_, v, __) => Container(
                            height: max(v * _height, 3),
                            margin: EdgeInsets.symmetric(horizontal: gap),
                            decoration: BoxDecoration(
                              color: (d['steps'] as int) >= goal
                                  ? colors.primary
                                  : colors.primary.withValues(alpha: 0.35),
                              borderRadius: const BorderRadius.vertical(
                                  top: Radius.circular(6)),
                            ),
                          ),
                        ),
                        SizedBox(
                          height: _labelHeight,
                          child: Center(
                            child: Text(
                              _label(i, d['date'] as String),
                              style: text.labelSmall,
                              softWrap: false,
                              overflow: TextOverflow.visible,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
            ],
          ),
        ],
      ),
    );
  }
}

class _VersusFriends extends StatelessWidget {
  const _VersusFriends(this.board, this.username);

  final List<dynamic> board;
  final String? username;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final others = board.where((r) => r['username'] != username).toList();
    if (others.isEmpty) {
      return const Card(
        child: ListTile(
          leading: Icon(Icons.group_outlined, size: 32),
          title: Text('Compare with friends'),
          subtitle: Text('Add friends to see how you stack up'),
        ),
      );
    }
    final mine =
        board.firstWhere((r) => r['username'] == username)['steps'] as int;
    final avg =
        others.fold<int>(0, (a, r) => a + (r['steps'] as int)) ~/ others.length;
    final top = max(max(mine, avg), 1);

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('You vs your friends', style: text.titleMedium),
            Text('Last 7 days', style: text.bodySmall),
            const SizedBox(height: 12),
            _CompareBar(
                'You', mine, top, Theme.of(context).colorScheme.primary),
            const SizedBox(height: 8),
            _CompareBar('Friends average', avg, top, const Color(0xFF2F80ED)),
          ],
        ),
      ),
    );
  }
}

class _CompareBar extends StatelessWidget {
  const _CompareBar(this.label, this.steps, this.top, this.color);

  final String label;
  final int steps;
  final int top;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        SizedBox(width: 110, child: Text(label)),
        Expanded(
          child: AnimatedBar(
              value: steps / top, ms: 700, height: 14, color: color),
        ),
        const SizedBox(width: 8),
        Text(formatNumber(steps),
            style: const TextStyle(fontWeight: FontWeight.bold)),
      ],
    );
  }
}

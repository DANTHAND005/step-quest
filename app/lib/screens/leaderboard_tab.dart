import 'package:flutter/material.dart';

import '../api.dart';
import '../widgets.dart';

class LeaderboardTab extends StatefulWidget {
  const LeaderboardTab({super.key, required this.api});

  final Api api;

  @override
  State<LeaderboardTab> createState() => _LeaderboardTabState();
}

class _LeaderboardTabState extends State<LeaderboardTab> {
  String _range = 'week';

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
          child: SizedBox(
            width: double.infinity,
            child: SegmentedButton<String>(
              segments: const [
                ButtonSegment(value: 'today', label: Text('Today')),
                ButtonSegment(value: 'week', label: Text('Last 7 days')),
              ],
              selected: {_range},
              onSelectionChanged: (picked) =>
                  setState(() => _range = picked.first),
            ),
          ),
        ),
        Expanded(
          child: LoadView<List<dynamic>>(
            key: ValueKey(_range),
            load: () => widget.api.leaderboard(_range),
            autoRefresh: const Duration(seconds: 5),
            builder: (context, rows, reload) => ListView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.symmetric(horizontal: 12),
              children: [
                FadeSlideIn(
                    child: _Podium(rows: rows, me: widget.api.username)),
                const SizedBox(height: 12),
                for (final (i, row) in rows.indexed.skip(3))
                  FadeSlideIn(
                    index: i,
                    child: _RankRow(
                      rank: i + 1,
                      name: row['name'] as String,
                      bio: row['bio'] as String?,
                      avatar: row['avatar'] as String?,
                      steps: row['steps'] as int,
                      isMe: row['username'] == widget.api.username,
                    ),
                  ),
                if (rows.length <= 1)
                  const Padding(
                    padding: EdgeInsets.all(24),
                    child: Text(
                      'Add friends in the Friends tab to see how you stack up.',
                      textAlign: TextAlign.center,
                    ),
                  ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

class _RankRow extends StatelessWidget {
  const _RankRow({
    required this.rank,
    required this.name,
    required this.bio,
    required this.avatar,
    required this.steps,
    required this.isMe,
  });

  final int rank;
  final String name;
  final String? bio;
  final String? avatar;
  final int steps;
  final bool isMe;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Card(
      color: isMe ? Theme.of(context).colorScheme.primaryContainer : null,
      child: ListTile(
        leading: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            SizedBox(
              width: 28,
              child: Text(
                '$rank',
                style: text.titleLarge,
                textAlign: TextAlign.center,
              ),
            ),
            const SizedBox(width: 12),
            Avatar(name, item: avatar),
          ],
        ),
        title: Text(isMe ? '$name · you' : name),
        subtitle: bio == null ? null : Text(bio!),
        trailing: CountUp(steps, suffix: ' steps', style: text.titleMedium),
      ),
    );
  }
}

class _Podium extends StatelessWidget {
  const _Podium({required this.rows, required this.me});

  final List<dynamic> rows;
  final String? me;

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        for (final i in const [1, 0, 2])
          Expanded(
              child: i < rows.length ? _spot(context, i) : const SizedBox()),
      ],
    );
  }

  Widget _spot(BuildContext context, int i) {
    final row = rows[i] as Map<String, dynamic>;
    final name = row['name'] as String;
    final isMe = row['username'] == me;
    final character = (row['avatar'] as String?) ?? 'blob';
    final text = Theme.of(context).textTheme;
    return Column(
      children: [
        SizedBox(
          height: 210,
          child: LayoutBuilder(
            builder: (context, box) => OverflowBox(
              maxWidth: box.maxWidth * 1.6,
              child: Model3D('assets/models/podium${i + 1}_$character.glb'),
            ),
          ),
        ),
        Text(
          isMe ? '$name · you' : name,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
          style: text.titleSmall
              ?.copyWith(fontWeight: isMe ? FontWeight.bold : null),
        ),
        CountUp(row['steps'] as int, style: text.bodySmall),
      ],
    );
  }
}

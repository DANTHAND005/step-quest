import 'package:flutter/material.dart';

import '../api.dart';
import '../widgets.dart';

class FriendStatsScreen extends StatelessWidget {
  const FriendStatsScreen(
      {super.key, required this.api, required this.username});

  final Api api;
  final String username;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('@$username')),
      body: LoadView<Map<String, dynamic>>(
        load: () => api.friendStats(username),
        builder: (context, data, reload) {
          final text = Theme.of(context).textTheme;
          final colors = Theme.of(context).colorScheme;
          final progress = data['progress'] as Map<String, dynamic>;
          final badges = (progress['badges'] as List<dynamic>)
              .cast<Map<String, dynamic>>();
          final characters = (data['characters'] as List<dynamic>)
              .cast<Map<String, dynamic>>();
          final owned = characters.where((c) => c['owned'] == true).length;
          final streak = progress['streak'] as int;

          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              FadeSlideIn(
                child: Column(
                  children: [
                    Avatar(data['name'] as String,
                        item: data['avatar'] as String?, radius: 48),
                    const SizedBox(height: 12),
                    Text(data['name'] as String, style: text.headlineSmall),
                    if ((data['bio'] as String).isNotEmpty)
                      Text(data['bio'] as String, style: text.bodyMedium),
                  ],
                ),
              ),
              const SizedBox(height: 16),
              FadeSlideIn(
                index: 1,
                child: StatPair(
                    StatCard(
                      color: colors.primaryContainer,
                      icon: Icons.directions_walk,
                      label: 'Today',
                      value: data['today'] as int,
                    ),
                    StatCard(
                      color: colors.secondaryContainer,
                      icon: Icons.calendar_today,
                      label: 'Last 7 days',
                      value: data['week'] as int,
                    )),
              ),
              const SizedBox(height: 8),
              FadeSlideIn(
                index: 2,
                child: StatPair(
                    StatCard(
                      color: colors.tertiaryContainer,
                      icon: Icons.terrain,
                      label: 'All time',
                      value: data['total'] as int,
                    ),
                    StatCard(
                      color: colors.surfaceContainerHighest,
                      icon: Icons.local_fire_department,
                      label: 'Streak (days)',
                      value: streak,
                    )),
              ),
              const SizedBox(height: 8),
              FadeSlideIn(
                index: 3,
                child: Card(
                  child: ListTile(
                    leading: const Icon(Icons.star_rounded, size: 32),
                    title: Text('Level ${progress['level']}'),
                    subtitle: Text(
                        'Best streak ${progress['best_streak']} days, goal ${formatNumber(progress['goal'] as int)} steps'),
                  ),
                ),
              ),
              const SizedBox(height: 16),
              Text(
                  'Badges: ${badges.where((b) => b['earned'] == true).length} of ${badges.length}',
                  style: text.titleMedium),
              const SizedBox(height: 8),
              Wrap(
                spacing: 12,
                runSpacing: 12,
                children: [
                  for (final b in badges)
                    Tooltip(
                      message: b['name'] as String,
                      child: Owned('assets/badges/${b['id']}.png',
                          owned: b['earned'] == true, size: 56),
                    ),
                ],
              ),
              const SizedBox(height: 16),
              Text('Characters: $owned of ${characters.length}',
                  style: text.titleMedium),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  for (final c in characters)
                    Owned('assets/characters/${c['item']}.png',
                        owned: c['owned'] == true, size: 52),
                ],
              ),
            ],
          );
        },
      ),
    );
  }
}

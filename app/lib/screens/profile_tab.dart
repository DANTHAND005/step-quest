import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../api.dart';
import '../widgets.dart';
import 'login_screen.dart';

const _profileColors = [
  '#2DB55D',
  '#2F80ED',
  '#8E44AD',
  '#E91E63',
  '#FB8C00',
  '#00A896',
  '#E53935',
  '#5C6BC0',
];

Future<void> _editProfile(
  BuildContext context,
  Api api,
  Map<String, dynamic> profile,
  Future<void> Function() reload,
) async {
  final name = TextEditingController(text: profile['display_name'] as String);
  final bio = TextEditingController(text: profile['bio'] as String);
  var color = profile['color'] as String;
  final save = await showModalBottomSheet<bool>(
    context: context,
    isScrollControlled: true,
    builder: (_) => StatefulBuilder(
      builder: (context, setState) => Padding(
        padding: EdgeInsets.fromLTRB(
            24, 24, 24, 24 + MediaQuery.viewInsetsOf(context).bottom),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text('Edit profile', style: Theme.of(context).textTheme.titleLarge),
            const SizedBox(height: 16),
            TextField(
              controller: name,
              maxLength: 20,
              decoration: InputDecoration(
                  labelText: 'Display name', hintText: api.username),
            ),
            const SizedBox(height: 4),
            TextField(
              controller: bio,
              maxLength: 60,
              decoration: const InputDecoration(labelText: 'Bio'),
            ),
            const SizedBox(height: 12),
            Wrap(
              spacing: 12,
              runSpacing: 12,
              children: [
                for (final c in _profileColors)
                  Semantics(
                    button: true,
                    selected: c == color,
                    label: 'Theme color $c',
                    child: GestureDetector(
                      onTap: () => setState(() => color = c),
                      child: CircleAvatar(
                        radius: 20,
                        backgroundColor: Api.colorFromHex(c),
                        child: c == color
                            ? const Icon(Icons.check, color: Colors.white)
                            : null,
                      ),
                    ),
                  ),
              ],
            ),
            const SizedBox(height: 20),
            FilledButton(
                onPressed: () => Navigator.pop(context, true),
                child: const Text('Save')),
          ],
        ),
      ),
    ),
  );
  final (newName, newBio) = (name.text, bio.text);
  name.dispose();
  bio.dispose();
  if (save != true || !context.mounted) return;
  await tryApi(context, () async {
    await api.saveProfile(newName, color, newBio);
    await reload();
  });
}

class _BadgeShelf extends StatelessWidget {
  const _BadgeShelf(this.badges);

  final List<dynamic> badges;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final colors = Theme.of(context).colorScheme;
    final earned = badges.where((b) => b['earned'] as bool).length;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('Badges  $earned/${badges.length}', style: text.titleMedium),
        const SizedBox(height: 8),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final b in badges)
              Opacity(
                opacity: b['earned'] as bool ? 1 : 0.45,
                child: Container(
                  width: 104,
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: b['earned'] as bool
                        ? colors.tertiaryContainer
                        : Colors.white,
                    borderRadius: BorderRadius.circular(20),
                    border:
                        Border.all(color: const Color(0xFFEBDDBF), width: 2),
                  ),
                  child: Column(
                    children: [
                      Image.asset('assets/badges/${b['id']}.png',
                          width: 52, height: 52),
                      Text(
                        b['name'] as String,
                        style: text.labelLarge,
                        textAlign: TextAlign.center,
                      ),
                      Text(
                        b['about'] as String,
                        style: text.labelSmall,
                        textAlign: TextAlign.center,
                      ),
                    ],
                  ),
                ),
              ),
          ],
        ),
      ],
    );
  }
}

class _CharacterShelf extends StatelessWidget {
  const _CharacterShelf({required this.api, required this.reload});

  final Api api;
  final Future<void> Function() reload;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return LoadView<Map<String, dynamic>>(
      load: api.collection,
      builder: (context, data, reloadShelf) {
        final chosen = (data['equipped'] as String?) ?? 'blob';
        final items = data['items'] as List<dynamic>;
        final found = items.where((i) => i['owned'] == true).length;
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Your characters: $found of ${items.length}',
                style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                for (final i in items)
                  Semantics(
                    button: i['owned'] == true,
                    selected: i['item'] == chosen,
                    label: 'Character ${i['item']}',
                    child: GestureDetector(
                      onTap: i['owned'] != true
                          ? null
                          : () => tryApi(context, () async {
                                await api.setAvatar(i['item'] as String);
                                await reloadShelf();
                                await reload();
                              }),
                      child: Container(
                        padding: const EdgeInsets.all(6),
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(18),
                          border: Border.all(
                            color: i['item'] == chosen
                                ? colors.primary
                                : rarityColors[i['rarity']]!.withValues(
                                    alpha: i['owned'] == true ? 1 : 0.3),
                            width: i['item'] == chosen ? 3 : 2,
                          ),
                        ),
                        child: Owned('assets/characters/${i['item']}.png',
                            owned: i['owned'] == true, size: 56),
                      ),
                    ),
                  ),
              ],
            ),
          ],
        );
      },
    );
  }
}

class ProfileTab extends StatelessWidget {
  const ProfileTab({super.key, required this.api});

  final Api api;

  Future<void> _logOut(BuildContext context) async {
    await api.logout();
    if (!context.mounted) return;
    Navigator.of(context).pushAndRemoveUntil(
      MaterialPageRoute(builder: (_) => LoginScreen(api: api)),
      (_) => false,
    );
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final token = api.token ?? '';

    return LoadView<Map<String, dynamic>>(
      load: api.home,
      builder: (context, me, reload) {
        final profile = me['profile'] as Map<String, dynamic>;
        final name = profile['name'] as String;
        final bio = profile['bio'] as String;
        return ListView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(16),
          children: [
            ListTile(
              contentPadding: EdgeInsets.zero,
              leading: Avatar(name, item: me['avatar'] as String?, radius: 28),
              title: Text(name, style: text.titleLarge),
              subtitle: Text(bio.isEmpty ? '@${profile['username']}' : bio),
              trailing: IconButton.filledTonal(
                icon: const Icon(Icons.edit_outlined),
                tooltip: 'Edit profile',
                onPressed: () => _editProfile(context, api, profile, reload),
              ),
            ),
            const SizedBox(height: 16),
            _BadgeShelf((me['progress'] as Map<String, dynamic>)['badges']
                as List<dynamic>),
            const SizedBox(height: 24),
            _CharacterShelf(api: api, reload: reload),
            const SizedBox(height: 24),
            Text('iPhone Shortcut', style: text.titleMedium),
            const SizedBox(height: 4),
            Text(
              'The Shortcut sends your Apple Health steps to the server. '
              'Put this token in its Authorization header. '
              "For the address, use your PC's Tailscale IP with port 8000, not localhost. "
              'Full steps are in shortcut/README.md.',
              style: text.bodyMedium,
            ),
            const SizedBox(height: 8),
            Card(
              child: ListTile(
                title: const Text('Your token'),
                subtitle: SelectableText(token,
                    style: const TextStyle(fontFamily: 'monospace')),
                trailing: IconButton(
                  icon: const Icon(Icons.copy),
                  tooltip: 'Copy token',
                  onPressed: () {
                    Clipboard.setData(ClipboardData(text: token));
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(content: Text('Token copied')),
                    );
                  },
                ),
              ),
            ),
            const SizedBox(height: 32),
            OutlinedButton.icon(
              onPressed: () => _logOut(context),
              icon: const Icon(Icons.logout),
              label: const Text('Log out'),
            ),
            const SizedBox(height: 8),
            Center(
                child:
                    Text('Connected to ${api.server}', style: text.bodySmall)),
          ],
        );
      },
    );
  }
}

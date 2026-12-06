import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart' show Color;
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

class ApiError implements Exception {
  ApiError(this.message);

  final String message;

  @override
  String toString() => message;
}

class Api {
  Api._(this._prefs);

  final SharedPreferences _prefs;

  static Future<Api> load() async =>
      Api._(await SharedPreferences.getInstance());

  static const _apiUrl = String.fromEnvironment('API_URL');

  static String get defaultServer => _apiUrl.isNotEmpty
      ? _apiUrl
      : !kIsWeb && defaultTargetPlatform == TargetPlatform.android
          ? 'http://10.0.2.2:8000'
          : kIsWeb
              ? (Uri.base.scheme == 'https'
                  ? Uri.base.origin
                  : 'http://${Uri.base.host}:8000')
              : 'http://localhost:8000';

  late final accent = ValueNotifier(colorFromHex(_prefs.getString('accent')));

  static const defaultAccent = '#2DB55D';

  static Color colorFromHex(String? hex) =>
      Color(int.parse('FF${(hex ?? defaultAccent).substring(1)}', radix: 16));

  void _setAccent(String hex) {
    _prefs.setString('accent', hex);
    accent.value = colorFromHex(hex);
  }

  String get server => _prefs.getString('server') ?? defaultServer;
  String? get token => _prefs.getString('token');
  String? get username => _prefs.getString('username');
  bool get loggedIn => token != null;

  Future<void> signup(String server, String username, String password) =>
      _logIn('/auth/signup', server, username, password);

  Future<void> login(String server, String username, String password) =>
      _logIn('/auth/login', server, username, password);

  Future<void> _logIn(
      String path, String server, String username, String password) async {
    await _prefs.setString(
        'server', server.trim().replaceAll(RegExp(r'/+$'), ''));
    final data = await _send(
        'POST', path, {'username': username.trim(), 'password': password});
    await _prefs.setString('token', data['token'] as String);
    await _prefs.setString('username', username.trim());
  }

  Future<void> logout() async {
    await _prefs.remove('token');
    await _prefs.remove('username');
    await _prefs.remove('accent');
    accent.value = colorFromHex(null);
  }

  Future<Map<String, dynamic>> me() => _get('/me');

  Future<List<dynamic>> quests() => _get('/quests');

  Future<void> claimQuest(String id) => _send('POST', '/quests/$id/claim');

  Future<List<dynamic>> shop() => _get('/shop');

  Future<Map<String, dynamic>> buy(String product) async =>
      await _send('POST', '/shop/$product') as Map<String, dynamic>;

  Future<Map<String, dynamic>> collection() => _get('/collection');

  Future<void> setAvatar(String item) =>
      _send('POST', '/avatar', {'item': item});

  Future<Map<String, dynamic>> history() => _get('/history');

  Future<Map<String, dynamic>> progress() => _get('/progress');

  Future<void> setGoal(int steps) => _send('POST', '/goal', {'goal': steps});

  Future<Map<String, dynamic>> profile() async {
    final p = await _get<Map<String, dynamic>>('/profile');
    _setAccent(p['color'] as String);
    return p;
  }

  Future<void> saveProfile(String displayName, String color, String bio) async {
    await _send('POST', '/profile', {
      'display_name': displayName,
      'color': color,
      'bio': bio,
    });
    _setAccent(color);
  }

  Future<Map<String, dynamic>> home() async {
    final all =
        await Future.wait<Object>([me(), progress(), profile(), shop()]);
    return {
      ...(all[0] as Map<String, dynamic>),
      'progress': all[1],
      'profile': all[2],
      'shop': all[3],
    };
  }

  Future<Map<String, dynamic>> friends() => _get('/friends');

  Future<Map<String, dynamic>> friendStats(String username) =>
      _get('/friends/$username/stats');

  Future<void> requestFriend(String username) =>
      _send('POST', '/friends/request', {'username': username.trim()});

  Future<void> acceptFriend(int fromId) =>
      _send('POST', '/friends/$fromId/accept');

  Future<List<dynamic>> leaderboard(String range) =>
      _get('/leaderboard?range=$range');

  Future<T> _get<T>(String path) async => await _send('GET', path) as T;

  Future<dynamic> _send(String method, String path,
      [Map<String, dynamic>? body]) async {
    final uri = Uri.parse('$server$path');
    final headers = {
      'Content-Type': 'application/json',
      if (token != null) 'Authorization': 'Bearer $token',
    };

    final http.Response res;
    try {
      final request = method == 'GET'
          ? http.get(uri, headers: headers)
          : http.post(uri, headers: headers, body: jsonEncode(body ?? {}));
      res = await request.timeout(const Duration(seconds: 10));
    } catch (_) {
      throw ApiError("Can't reach the server at $server. Is it running?");
    }

    final data = res.body.isEmpty ? null : jsonDecode(res.body);
    if (res.statusCode == 401 && !path.startsWith('/auth')) {
      throw ApiError(
          'Your login expired. Log out from Profile and log in again.');
    }
    if (res.statusCode >= 400) throw ApiError(_errorMessage(data));
    return data;
  }

  static String _errorMessage(dynamic data) {
    final detail = data is Map ? data['detail'] : null;
    if (detail is String) return detail;
    if (detail is List && detail.isNotEmpty && detail.first is Map) {
      return '${detail.first['msg']}';
    }
    return 'Something went wrong. Try again.';
  }
}

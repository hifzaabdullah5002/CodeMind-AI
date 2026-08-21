import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../core/api/api_client.dart';
import '../models/models.dart';

const _tokenPrefsKey = 'codemind_auth_token';

final apiClientProvider = Provider<ApiClient>((ref) => ApiClient());

final themeModeProvider = StateProvider<ThemeMode>((ref) => ThemeMode.system);

/// Holds the currently-uploaded repo for the chat screen. Null until a
/// repo has been uploaded this session.
final currentRepoProvider = StateProvider<RepoInfo?>((ref) => null);

/// Auth state for the whole app. `loading` covers the brief startup window
/// where a persisted token is being restored/validated -- the splash
/// screen waits on this before deciding where to route.
class AuthState {
  final AppUser? user;
  final String? token;
  final bool loading;
  final String? error;

  const AuthState({this.user, this.token, this.loading = true, this.error});

  bool get isAuthenticated => token != null && user != null;

  AuthState copyWith({AppUser? user, String? token, bool? loading, String? error}) {
    return AuthState(
      user: user ?? this.user,
      token: token ?? this.token,
      loading: loading ?? this.loading,
      error: error,
    );
  }
}

class AuthNotifier extends StateNotifier<AuthState> {
  final ApiClient _api;

  AuthNotifier(this._api) : super(const AuthState(loading: true)) {
    _api.onUnauthorized = () => forceLogout('Session expired. Please log in again.');
    _restore();
  }

  Future<void> _restore() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString(_tokenPrefsKey);
    if (token == null) {
      state = const AuthState(loading: false);
      return;
    }
    _api.token = token;
    try {
      final json = await _api.getMe();
      state = AuthState(user: AppUser.fromJson(json), token: token, loading: false);
    } catch (_) {
      // token is stale/invalid -- clear it silently and fall back to login
      await prefs.remove(_tokenPrefsKey);
      _api.token = null;
      state = const AuthState(loading: false);
    }
  }

  Future<void> login(String usernameOrEmail, String password) async {
    state = state.copyWith(loading: true, error: null);
    try {
      final json = await _api.login(usernameOrEmail, password);
      await _applyAuthResponse(json);
    } catch (e) {
      state = AuthState(loading: false, error: e.toString());
      rethrow;
    }
  }

  Future<void> signup(String username, String email, String password) async {
    state = state.copyWith(loading: true, error: null);
    try {
      final json = await _api.signup(username, email, password);
      await _applyAuthResponse(json);
    } catch (e) {
      state = AuthState(loading: false, error: e.toString());
      rethrow;
    }
  }

  Future<void> _applyAuthResponse(Map<String, dynamic> json) async {
    final token = json['access_token'] as String;
    final user = AppUser.fromJson(json['user'] as Map<String, dynamic>);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_tokenPrefsKey, token);
    _api.token = token;
    state = AuthState(user: user, token: token, loading: false);
  }

  Future<void> logout() async {
    try {
      await _api.logout();
    } catch (_) {
      // best-effort -- still clear local state even if the call fails
      // (e.g. token already expired)
    }
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_tokenPrefsKey);
    _api.token = null;
    state = const AuthState(loading: false);
  }

  void forceLogout(String reason) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_tokenPrefsKey);
    _api.token = null;
    state = AuthState(loading: false, error: reason);
  }
}

final authProvider = StateNotifierProvider<AuthNotifier, AuthState>(
  (ref) => AuthNotifier(ref.watch(apiClientProvider)),
);

final dashboardProvider = FutureProvider.autoDispose<DashboardStats>((ref) async {
  final api = ref.watch(apiClientProvider);
  final json = await api.getDashboard();
  return DashboardStats.fromJson(json);
});

final repoHistoryProvider = FutureProvider.autoDispose<List<dynamic>>((ref) async {
  final api = ref.watch(apiClientProvider);
  return api.getRepoHistory();
});

final predictionHistoryProvider = FutureProvider.autoDispose<List<dynamic>>((ref) async {
  final api = ref.watch(apiClientProvider);
  return api.getPredictionHistory();
});

/// Chat messages for the currently uploaded repo: each entry is either a
/// user question (String) or the list of ChatMatch results that answered it.
class ChatEntry {
  final String question;
  final List<ChatMatch>? matches;
  final String? error;
  ChatEntry({required this.question, this.matches, this.error});
}

class ChatHistoryNotifier extends StateNotifier<List<ChatEntry>> {
  ChatHistoryNotifier() : super([]);

  void add(ChatEntry entry) => state = [...state, entry];
  void clear() => state = [];
}

final chatHistoryProvider = StateNotifierProvider<ChatHistoryNotifier, List<ChatEntry>>(
  (ref) => ChatHistoryNotifier(),
);

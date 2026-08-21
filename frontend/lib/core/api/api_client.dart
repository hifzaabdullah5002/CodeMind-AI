import 'dart:convert';
import 'package:http/http.dart' as http;

/// Wraps every backend call in one place. Base URL points at the local
/// FastAPI server -- this is a localhost-only project, no environment
/// switching needed.
class ApiClient {
  static const String baseUrl = 'http://127.0.0.1:8000';

  /// Set by AuthNotifier after login/signup/restore, cleared on logout.
  String? token;

  /// Called by _throwIfError whenever the backend returns 401 (missing,
  /// malformed, expired, or otherwise rejected token) -- wired by
  /// AuthNotifier to force a logout from wherever the app currently is,
  /// instead of every screen having to handle 401s itself.
  void Function()? onUnauthorized;

  Map<String, String> _headers({bool json = true}) => {
        if (json) 'Content-Type': 'application/json',
        if (token != null) 'Authorization': 'Bearer $token',
      };

  Future<Map<String, dynamic>> signup(String username, String email, String password) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/auth/signup'),
      headers: _headers(),
      body: jsonEncode({'username': username, 'email': email, 'password': password}),
    );
    _throwIfError(response);
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> login(String usernameOrEmail, String password) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/auth/login'),
      headers: _headers(),
      body: jsonEncode({'username_or_email': usernameOrEmail, 'password': password}),
    );
    _throwIfError(response);
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> getMe() async {
    final response = await http.get(Uri.parse('$baseUrl/api/auth/me'), headers: _headers());
    _throwIfError(response);
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<void> logout() async {
    final response = await http.post(Uri.parse('$baseUrl/api/auth/logout'), headers: _headers());
    _throwIfError(response);
  }

  Future<Map<String, dynamic>> uploadRepository(List<int> zipBytes, String fileName) async {
    final uri = Uri.parse('$baseUrl/api/repository/upload');
    final request = http.MultipartRequest('POST', uri)
      ..files.add(http.MultipartFile.fromBytes('file', zipBytes, filename: fileName));
    if (token != null) request.headers['Authorization'] = 'Bearer $token';
    final streamed = await request.send();
    final response = await http.Response.fromStream(streamed);
    _throwIfError(response);
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> chatQuery(String repoId, String question) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/chat/query'),
      headers: _headers(),
      body: jsonEncode({'repo_id': repoId, 'question': question}),
    );
    _throwIfError(response);
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> predictError(String message) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/classifier/predict'),
      headers: _headers(),
      body: jsonEncode({'message': message}),
    );
    _throwIfError(response);
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> getDashboard() async {
    final response = await http.get(Uri.parse('$baseUrl/api/dashboard'), headers: _headers());
    _throwIfError(response);
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<List<dynamic>> getRepoHistory() async {
    final response = await http.get(Uri.parse('$baseUrl/api/history/repositories'), headers: _headers());
    _throwIfError(response);
    return jsonDecode(response.body) as List<dynamic>;
  }

  Future<List<dynamic>> getPredictionHistory() async {
    final response = await http.get(Uri.parse('$baseUrl/api/history/predictions'), headers: _headers());
    _throwIfError(response);
    return jsonDecode(response.body) as List<dynamic>;
  }

  void _throwIfError(http.Response response) {
    if (response.statusCode >= 400) {
      final body = jsonDecode(response.body);
      final message = body['detail']?.toString() ?? 'Request failed (${response.statusCode})';
      if (response.statusCode == 401) onUnauthorized?.call();
      throw ApiException(message);
    }
  }
}

class ApiException implements Exception {
  final String message;
  ApiException(this.message);
  @override
  String toString() => message;
}

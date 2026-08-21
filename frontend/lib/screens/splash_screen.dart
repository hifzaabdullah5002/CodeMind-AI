import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../providers/providers.dart';
import 'home_shell.dart';
import 'login_screen.dart';

class SplashScreen extends ConsumerStatefulWidget {
  const SplashScreen({super.key});

  @override
  ConsumerState<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends ConsumerState<SplashScreen> {
  bool _minDelayDone = false;
  bool _navigated = false;

  @override
  void initState() {
    super.initState();
    Future.delayed(const Duration(milliseconds: 1400), () {
      _minDelayDone = true;
      _maybeNavigate();
    });
  }

  // Waits on both the branded splash delay AND the auth-restore check
  // (reading a persisted token + validating it against the backend), so
  // navigation only happens once both are settled -- whichever finishes last.
  void _maybeNavigate() {
    if (_navigated || !_minDelayDone || !mounted) return;
    final auth = ref.read(authProvider);
    if (auth.loading) return;

    _navigated = true;
    final target = auth.isAuthenticated ? const HomeShell() : const LoginScreen();
    Navigator.of(context).pushReplacement(MaterialPageRoute(builder: (_) => target));
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(authProvider, (previous, next) => _maybeNavigate());
    final scheme = Theme.of(context).colorScheme;
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Container(
              width: 84,
              height: 84,
              decoration: BoxDecoration(
                gradient: LinearGradient(colors: [scheme.primary, scheme.tertiary]),
                borderRadius: BorderRadius.circular(24),
              ),
              child: const Icon(Icons.auto_awesome_outlined, color: Colors.white, size: 42),
            ),
            const SizedBox(height: 24),
            Text('CodeMind AI', style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.bold)),
            const SizedBox(height: 6),
            Text('Understand code. Decode errors.', style: TextStyle(color: scheme.onSurfaceVariant)),
            const SizedBox(height: 32),
            SizedBox(width: 28, height: 28, child: CircularProgressIndicator(strokeWidth: 2.5, color: scheme.primary)),
          ],
        ),
      ),
    );
  }
}

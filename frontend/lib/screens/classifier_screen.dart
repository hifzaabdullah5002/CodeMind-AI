import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/theme/app_theme.dart';
import '../models/models.dart';
import '../providers/providers.dart';

class ClassifierScreen extends ConsumerStatefulWidget {
  const ClassifierScreen({super.key});

  @override
  ConsumerState<ClassifierScreen> createState() => _ClassifierScreenState();
}

class _ClassifierScreenState extends ConsumerState<ClassifierScreen> {
  final _controller = TextEditingController();
  bool _loading = false;
  PredictionResult? _result;
  String? _error;

  Future<void> _classify() async {
    final message = _controller.text.trim();
    if (message.isEmpty || _loading) return;

    setState(() {
      _loading = true;
      _error = null;
      _result = null;
    });

    try {
      final api = ref.read(apiClientProvider);
      final json = await api.predictError(message);
      setState(() => _result = PredictionResult.fromJson(json));
      ref.invalidate(dashboardProvider);
      ref.invalidate(predictionHistoryProvider);
    } catch (e) {
      setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;

    return Scaffold(
      appBar: AppBar(title: const Text('Error Classifier')),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(20, 8, 20, 20),
        children: [
          Text(
            'Paste an error message and get an instant category, likely cause, and fix.',
            style: TextStyle(color: scheme.onSurfaceVariant, fontSize: 13.5, height: 1.4),
          ),
          const SizedBox(height: 16),
          TextField(
            controller: _controller,
            maxLines: 4,
            style: const TextStyle(fontFamily: 'monospace', fontSize: 13.5),
            decoration: const InputDecoration(
              hintText: "e.g. Execution failed for task ':app:compileDebugKotlin'.",
              alignLabelWithHint: true,
            ),
          ),
          const SizedBox(height: 14),
          SizedBox(
            width: double.infinity,
            child: FilledButton.icon(
              onPressed: _loading ? null : _classify,
              icon: _loading
                  ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                  : const Icon(Icons.auto_fix_high_rounded, size: 19),
              label: Text(_loading ? 'Classifying...' : 'Classify Error'),
            ),
          ),
          const SizedBox(height: 24),
          if (_error != null) Text(_error!, style: TextStyle(color: scheme.error)),
          if (_result != null) _ResultCard(result: _result!),
        ],
      ),
    );
  }
}

class _ResultCard extends StatefulWidget {
  final PredictionResult result;
  const _ResultCard({required this.result});

  @override
  State<_ResultCard> createState() => _ResultCardState();
}

class _ResultCardState extends State<_ResultCard> {
  bool _copied = false;

  String _buildExportText(PredictionResult result) {
    final buffer = StringBuffer();
    if (result.confident) {
      buffer.writeln('**Category:** ${result.predictedCategory}');
      buffer.writeln('**Confidence:** ${((result.confidence ?? 0) * 100).toStringAsFixed(0)}%');
      buffer.writeln();
      buffer.writeln('**Possible Cause:** ${result.possibleCause}');
      buffer.writeln();
      buffer.writeln('**Suggested Fix:** ${result.suggestedFix}');
    } else {
      buffer.writeln('**Not confident enough to commit to one category**');
      for (final c in result.topCandidates ?? []) {
        buffer.writeln('- ${c['category']} — ${((c['confidence'] as num) * 100).toStringAsFixed(0)}%');
      }
    }
    buffer.writeln();
    buffer.writeln('**Error message:** ${result.message}');
    return buffer.toString();
  }

  Future<void> _copyResult() async {
    await Clipboard.setData(ClipboardData(text: _buildExportText(widget.result)));
    setState(() => _copied = true);
    Future.delayed(const Duration(seconds: 2), () {
      if (mounted) setState(() => _copied = false);
    });
  }

  @override
  Widget build(BuildContext context) {
    final result = widget.result;
    final scheme = Theme.of(context).colorScheme;

    if (!result.confident) {
      return Container(
        padding: const EdgeInsets.all(22),
        decoration: BoxDecoration(
          color: scheme.surfaceContainerLow,
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.help_outline_rounded, color: scheme.onSurfaceVariant),
                const SizedBox(width: 8),
                const Expanded(
                  child: Text('Not confident enough to commit to one category', style: TextStyle(fontWeight: FontWeight.w700)),
                ),
                _CopyButton(copied: _copied, onTap: _copyResult),
              ],
            ),
            const SizedBox(height: 14),
            Text('Closest candidates', style: TextStyle(color: scheme.onSurfaceVariant, fontSize: 12.5, fontWeight: FontWeight.w600)),
            const SizedBox(height: 8),
            ...(result.topCandidates ?? []).map(
              (c) => Padding(
                padding: const EdgeInsets.only(bottom: 4),
                child: Text('•  ${c['category']} — ${((c['confidence'] as num) * 100).toStringAsFixed(0)}%'),
              ),
            ),
          ],
        ),
      );
    }

    final color = CategoryStyles.colors[result.predictedCategory] ?? scheme.primary;
    final icon = CategoryStyles.icons[result.predictedCategory] ?? Icons.bug_report_rounded;
    final confidencePct = ((result.confidence ?? 0) * 100).toStringAsFixed(0);

    return Container(
      decoration: BoxDecoration(
        color: scheme.surfaceContainerLow,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.5)),
        boxShadow: [BoxShadow(color: color.withValues(alpha: 0.10), blurRadius: 20, offset: const Offset(0, 8))],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: double.infinity,
            padding: const EdgeInsets.fromLTRB(20, 18, 20, 18),
            decoration: BoxDecoration(
              color: color.withValues(alpha: 0.10),
              borderRadius: const BorderRadius.vertical(top: Radius.circular(20)),
            ),
            child: Row(
              children: [
                Container(
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(color: color.withValues(alpha: 0.18), borderRadius: BorderRadius.circular(12)),
                  child: Icon(icon, color: color, size: 22),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(result.predictedCategory ?? '',
                          style: Theme.of(context).textTheme.titleLarge?.copyWith(color: color, fontWeight: FontWeight.w800)),
                      const SizedBox(height: 6),
                      ClipRRect(
                        borderRadius: BorderRadius.circular(8),
                        child: LinearProgressIndicator(
                          value: result.confidence,
                          minHeight: 6,
                          backgroundColor: color.withValues(alpha: 0.15),
                          color: color,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text('$confidencePct% confidence', style: TextStyle(color: scheme.onSurfaceVariant, fontSize: 11.5)),
                    ],
                  ),
                ),
                _CopyButton(copied: _copied, onTap: _copyResult),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _InfoBlock(icon: Icons.info_outline_rounded, title: 'Possible Cause', body: result.possibleCause ?? '', color: color),
                const SizedBox(height: 18),
                _InfoBlock(icon: Icons.build_outlined, title: 'Suggested Fix', body: result.suggestedFix ?? '', color: color),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// Copy-to-clipboard icon button, mirroring the exact pattern already
/// established in widgets/match_card.dart (_copySnippet).
class _CopyButton extends StatelessWidget {
  final bool copied;
  final VoidCallback onTap;
  const _CopyButton({required this.copied, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Tooltip(
      message: copied ? 'Copied!' : 'Copy result',
      child: InkWell(
        borderRadius: BorderRadius.circular(8),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(6),
          child: Icon(
            copied ? Icons.check_rounded : Icons.copy_rounded,
            size: 18,
            color: copied ? Colors.green : scheme.onSurfaceVariant,
          ),
        ),
      ),
    );
  }
}

class _InfoBlock extends StatelessWidget {
  final IconData icon;
  final String title;
  final String body;
  final Color color;
  const _InfoBlock({required this.icon, required this.title, required this.body, required this.color});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(icon, size: 17, color: color),
            const SizedBox(width: 8),
            Text(title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13.5)),
          ],
        ),
        const SizedBox(height: 7),
        Text(body, style: TextStyle(color: scheme.onSurfaceVariant, height: 1.45, fontSize: 13.5)),
      ],
    );
  }
}

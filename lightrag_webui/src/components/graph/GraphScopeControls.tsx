import { useMemo } from 'react'
import Input from '@/components/ui/Input'
import Button from '@/components/ui/Button'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/Tooltip'
import { useSettingsStore } from '@/stores/settings'
import { formatSrnShort, isEmptySrn, validateSrn, validateSrnPrefix, type SrnValidationResult } from '@/lib/srn'
import { useTranslation } from 'react-i18next'
import { Info, RotateCcw } from 'lucide-react'

const GraphScopeControls = () => {
  const { t } = useTranslation()
  const graphSrn = useSettingsStore.use.graphSrn()
  const graphSrnPrefix = useSettingsStore.use.graphSrnPrefix()
  const setGraphSrn = useSettingsStore((state) => state.setGraphSrn)
  const setGraphSrnPrefix = useSettingsStore((state) => state.setGraphSrnPrefix)

  const srnValidation = useMemo<SrnValidationResult>(() => {
    if (isEmptySrn(graphSrn)) {
      return { valid: true }
    }
    return validateSrn(graphSrn)
  }, [graphSrn])

  const srnPrefixValidation = useMemo<SrnValidationResult>(() => {
    if (isEmptySrn(graphSrnPrefix)) {
      return { valid: true }
    }
    return validateSrnPrefix(graphSrnPrefix)
  }, [graphSrnPrefix])

  const scopeLabel = useMemo(() => {
    if (!isEmptySrn(graphSrn) && srnValidation.valid) {
      return formatSrnShort(graphSrn)
    }
    if (!isEmptySrn(graphSrnPrefix) && srnPrefixValidation.valid) {
      return `${graphSrnPrefix}*`
    }
    return ''
  }, [graphSrn, graphSrnPrefix, srnValidation.valid, srnPrefixValidation.valid])

  return (
    <div className="rounded-xl border bg-background/80 p-3 text-xs shadow-sm backdrop-blur">
      <div className="mb-2 flex items-center gap-1 font-medium">
        {t('graphPanel.scope.title')}
        <TooltipProvider>
          <Tooltip>
            <TooltipTrigger asChild>
              <span className="cursor-help text-muted-foreground">
                <Info className="h-3.5 w-3.5" aria-hidden="true" />
              </span>
            </TooltipTrigger>
            <TooltipContent side="bottom">
              <p className="max-w-xs text-[11px] leading-relaxed">
                {t('graphPanel.scope.tooltip')}
              </p>
            </TooltipContent>
          </Tooltip>
        </TooltipProvider>
      </div>

      <div className="flex flex-col gap-2">
        <div>
          <label htmlFor="graph_scope_srn" className="mb-1 block text-[11px] font-semibold">
            {t('graphPanel.scope.srnExact')}
          </label>
          <div className="flex items-center gap-2">
            <Input
              id="graph_scope_srn"
              value={graphSrn}
              onChange={(e) => setGraphSrn(e.target.value)}
              placeholder={t('graphPanel.scope.srnExactPlaceholder')}
              spellCheck={false}
              className={`h-8 flex-1 text-xs ${srnValidation.valid ? '' : 'border-red-500 focus-visible:ring-red-500'}`}
            />
            <Button
              type="button"
              variant="ghost"
              size="icon"
              onClick={() => setGraphSrn('')}
              tooltip={t('graphPanel.scope.clearExact')}
              disabled={isEmptySrn(graphSrn)}
            >
              <RotateCcw className="h-3 w-3" aria-hidden="true" />
            </Button>
          </div>
          {!srnValidation.valid && srnValidation.error && (
            <p className="mt-1 text-[11px] text-red-500">{t(srnValidation.error)}</p>
          )}
        </div>

        <div>
          <label htmlFor="graph_scope_prefix" className="mb-1 block text-[11px] font-semibold">
            {t('graphPanel.scope.srnPrefix')}
          </label>
          <div className="flex items-center gap-2">
            <Input
              id="graph_scope_prefix"
              value={graphSrnPrefix}
              onChange={(e) => setGraphSrnPrefix(e.target.value)}
              placeholder={t('graphPanel.scope.srnPrefixPlaceholder')}
              spellCheck={false}
              className={`h-8 flex-1 text-xs ${srnPrefixValidation.valid ? '' : 'border-red-500 focus-visible:ring-red-500'}`}
            />
            <Button
              type="button"
              variant="ghost"
              size="icon"
              onClick={() => setGraphSrnPrefix('')}
              tooltip={t('graphPanel.scope.clearPrefix')}
              disabled={isEmptySrn(graphSrnPrefix)}
            >
              <RotateCcw className="h-3 w-3" aria-hidden="true" />
            </Button>
          </div>
          {!srnPrefixValidation.valid && srnPrefixValidation.error && (
            <p className="mt-1 text-[11px] text-red-500">{t(srnPrefixValidation.error)}</p>
          )}
        </div>

        {!isEmptySrn(graphSrn) && !isEmptySrn(graphSrnPrefix) && (
          <p className="text-[11px] text-amber-600">
            {t('graphPanel.scope.exactOverridesPrefix')}
          </p>
        )}

        {scopeLabel && (
          <p className="text-[11px] text-muted-foreground">
            {t('graphPanel.scope.activeScopeLabel', { scope: scopeLabel })}
          </p>
        )}
      </div>
    </div>
  )
}

export default GraphScopeControls

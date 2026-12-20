// Choice of model version; kept apart from viewer.js so that pages can use it without loading three.js.

/**
 * Which version of a model to load as the main model: 'mobile' on phones and tablets (touch screen as the main
 * pointer, or little memory), 'full' on computers. Can be forced with ?detail=full or ?detail=mobile in the address.
 */
export function chooseDetail(model) {
  const forced = new URLSearchParams(location.search).get('detail');
  if (!model.mobile) return 'full';
  if (forced === 'full' || forced === 'mobile') return forced;
  return matchMedia('(pointer: coarse)').matches || (navigator.deviceMemory && navigator.deviceMemory <= 4) ? 'mobile' : 'full';
}

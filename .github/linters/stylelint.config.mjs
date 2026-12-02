export default {
  extends: ['stylelint-config-standard'],
  rules: {
    // IDs and animation names are used by script.js and layout.html.
    'selector-id-pattern': null,
    'keyframes-name-pattern': null,
    // The range syntax (width >= 768px) does not work in older browsers.
    'media-feature-range-notation': 'prefix',
    // Moving these rules would change which style wins.
    'no-descending-specificity': null,
    // Keep the section header comments together.
    'comment-empty-line-before': null,
    // inset does not work in older browsers.
    'declaration-block-no-redundant-longhand-properties': null,
  },
};

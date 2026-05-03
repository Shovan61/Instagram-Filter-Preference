<!-- AVrateVoyager rating template: rating/instagram_filter.tpl -->
<!-- Rates each image on: Quality, Appeal, Realism (5-point ACR scales) -->

<div class="rating-container">
  <div class="stimuli-area" id="stimuli_area">
    <!-- Image is injected here by the framework -->
    % include('stimuli.tpl')
  </div>

  <hr/>

  <div class="rating-scales">

    <!-- Scale 1: Overall Visual Quality -->
    <div class="scale-block">
      <h4>1. Overall Visual Quality</h4>
      <p class="scale-hint">How would you rate the technical quality of this image?</p>
      <div class="acr-scale" id="quality_scale">
        % for val, label in [(5,'Excellent'), (4,'Good'), (3,'Fair'), (2,'Poor'), (1,'Bad')]:
        <label class="acr-option">
          <input type="radio" name="quality" value="{{val}}" required/>
          <span class="acr-label">{{val}} – {{label}}</span>
        </label>
        % end
      </div>
    </div>

    <!-- Scale 2: Visual Appeal -->
    <div class="scale-block">
      <h4>2. Visual Appeal</h4>
      <p class="scale-hint">How appealing / aesthetically pleasing do you find this image?</p>
      <div class="acr-scale" id="appeal_scale">
        % for val, label in [(5,'Very appealing'), (4,'Appealing'), (3,'Neutral'), (2,'Unappealing'), (1,'Very unappealing')]:
        <label class="acr-option">
          <input type="radio" name="appeal" value="{{val}}" required/>
          <span class="acr-label">{{val}} – {{label}}</span>
        </label>
        % end
      </div>
    </div>

    <!-- Scale 3: Realism -->
    <div class="scale-block">
      <h4>3. Realism</h4>
      <p class="scale-hint">How realistic does this image look (i.e., could it be a real photograph)?</p>
      <div class="acr-scale" id="realism_scale">
        % for val, label in [(5,'Completely realistic'), (4,'Mostly realistic'), (3,'Somewhat realistic'), (2,'Mostly unrealistic'), (1,'Not realistic at all')]:
        <label class="acr-option">
          <input type="radio" name="realism" value="{{val}}" required/>
          <span class="acr-label">{{val}} – {{label}}</span>
        </label>
        % end
      </div>
    </div>

  </div><!-- /.rating-scales -->
</div><!-- /.rating-container -->

<style>
.rating-container { max-width: 800px; margin: 0 auto; font-family: sans-serif; }
.scale-block { margin-bottom: 2em; background: #f8f8f8; padding: 1em 1.5em; border-radius: 8px; }
.scale-block h4 { margin-top: 0; }
.scale-hint { color: #555; font-size: 0.9em; }
.acr-scale { display: flex; flex-direction: column; gap: 6px; }
.acr-option { display: flex; align-items: center; gap: 10px; cursor: pointer; }
.acr-option input { accent-color: #E1306C; }
.acr-label { font-size: 0.95em; }
</style>

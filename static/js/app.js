// Stock Scanner Web App - Frontend JavaScript

$(document).ready(function() {
    // Handle form submission
    $('#stock-form').on('submit', function(e) {
        e.preventDefault();
        
        // Get input values
        const symbolsInput = $('#stock-symbols').val().trim();
        const days = parseInt($('#days').val());
        
        // Validate input
        if (!symbolsInput) {
            showError('Please enter at least one stock symbol');
            return;
        }
        
        // Parse symbols
        const symbols = symbolsInput.split(',')
            .map(s => s.trim().toUpperCase())
            .filter(s => s.length > 0);
        
        if (symbols.length === 0) {
            showError('Please enter valid stock symbols');
            return;
        }
        
        // Show loading indicator
        $('#loading').removeClass('d-none');
        $('#results-container').addClass('d-none');
        
        // Send request to server
        $.ajax({
            url: '/analyze',
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({
                symbols: symbols,
                days: days
            }),
            success: function(data) {
                displayResults(data);
            },
            error: function(xhr, status, error) {
                showError('Error analyzing stocks: ' + error);
            },
            complete: function() {
                $('#loading').addClass('d-none');
            }
        });
    });
    
    // Function to display results
    function displayResults(results) {
        const $resultsContainer = $('#results-container');
        const $accordion = $('#results-accordion');
        
        // Clear previous results
        $accordion.empty();
        
        // Check if we have any results
        if (results.length === 0) {
            showError('No results returned from the server');
            return;
        }
        
        // Process each stock result
        results.forEach(function(result, index) {
            const symbol = result.symbol;
            const signals = result.signals || [];
            const hasError = result.error !== undefined;
            
            // Create accordion item
            const $accordionItem = $(`
                <div class="accordion-item">
                    <h2 class="accordion-header" id="heading-${symbol}">
                        <button class="accordion-button ${index > 0 ? 'collapsed' : ''}" type="button" 
                                data-bs-toggle="collapse" data-bs-target="#collapse-${symbol}" 
                                aria-expanded="${index === 0}" aria-controls="collapse-${symbol}">
                            <strong>${symbol}</strong> 
                            <span class="ms-3 badge ${signals.length > 0 ? 'bg-primary' : 'bg-secondary'}">
                                ${signals.length} signal${signals.length !== 1 ? 's' : ''}
                            </span>
                        </button>
                    </h2>
                    <div id="collapse-${symbol}" class="accordion-collapse collapse ${index === 0 ? 'show' : ''}" 
                         aria-labelledby="heading-${symbol}" data-bs-parent="#results-accordion">
                        <div class="accordion-body">
                            ${hasError ? `<div class="error-message">${result.error}</div>` : ''}
                            ${renderStockContent(result)}
                        </div>
                    </div>
                </div>
            `);
            
            $accordion.append($accordionItem);
        });
        
        // Show results container
        $resultsContainer.removeClass('d-none');
        
        // Initialize charts if any
        results.forEach(function(result) {
            if (result.chart) {
                try {
                    const chartData = JSON.parse(result.chart);
                    Plotly.newPlot(`chart-${result.symbol}`, chartData.data, chartData.layout);
                } catch (e) {
                    console.error('Error rendering chart:', e);
                }
            }
        });
    }
    
    // Function to render stock content
    function renderStockContent(result) {
        const symbol = result.symbol;
        const signals = result.signals || [];
        
        if (result.error) {
            return `<p>Unable to analyze ${symbol}: ${result.error}</p>`;
        }
        
        let content = '';
        
        // Add chart if available
        if (result.chart) {
            content += `<div id="chart-${symbol}" class="chart-container"></div>`;
        }
        
        // Add signals table if we have signals
        if (signals.length > 0) {
            content += `
                <h4>SMA Crossover Signals</h4>
                <div class="table-responsive">
                    <table class="table table-striped table-hover signal-table">
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Signal</th>
                                <th>Price</th>
                                <th>SMA2</th>
                            <th>SMA12</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            
            signals.forEach(function(signal) {
                const signalClass = signal.signal === 'BUY' ? 'signal-buy' : 'signal-sell';
                
                content += `
                    <tr>
                        <td>${signal.date}</td>
                        <td class="${signalClass}">${signal.signal}</td>
                        <td>$${signal.price}</td>
                        <td>$${signal.SMA2}</td>
                                <td>$${signal.SMA12}</td>
                    </tr>
                `;
            });
            
            content += `
                        </tbody>
                    </table>
                </div>
            `;
        } else {
            content += `<p>No SMA crossover signals detected for ${symbol} in the selected time period.</p>`;
        }
        
        return content;
    }
    
    // Function to show error message
    function showError(message) {
        const $alert = $(`
            <div class="alert alert-danger alert-dismissible fade show" role="alert">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
            </div>
        `);
        
        // Remove any existing alerts
        $('.alert').remove();
        
        // Add the alert before the form
        $('#stock-form').before($alert);
        
        // Hide loading indicator
        $('#loading').addClass('d-none');
    }
    
    // Example stocks button
    $('#example-stocks').on('click', function() {
        $('#stock-symbols').val('AAPL,MSFT,GOOGL,AMZN,TSLA');
    });
});